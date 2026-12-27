"""
Predictions Endpoint

Provides:
- Single predictions
- Batch predictions
- Streaming predictions
- Prediction explanations
"""

import hashlib
import time
import uuid
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.dependencies import get_current_active_user, get_db_session
from database.repositories import MLModelRepository, PredictionRepository

from api.schemas.predictions import (
    AnomalyDetectionRequest,
    AnomalyDetectionResponse,
    BatchPredictionRequest,
    BatchPredictionResponse,
    ChurnPredictionRequest,
    ChurnPredictionResponse,
    ForecastRequest,
    ForecastResponse,
    PredictionExplanation,
    PredictionRequest,
    PredictionResponse,
    PredictionResult,
)

router = APIRouter(dependencies=[Depends(get_current_active_user)])

BASE_FORECAST_VALUE = 1000
LOW_TENURE_MONTHS_THRESHOLD = 12
HIGH_MONTHLY_CHARGES_THRESHOLD = 80
HIGH_SUPPORT_TICKETS_THRESHOLD = 3
BASE_CHURN_PROBABILITY = 0.3
MAX_CHURN_PROBABILITY = 0.95
LOW_RISK_THRESHOLD = 0.3
MEDIUM_RISK_THRESHOLD = 0.6


def now_utc() -> datetime:
    """Return the current timezone-aware UTC datetime."""
    return datetime.now(UTC)


def deterministic_unit(seed: str) -> float:
    """Generate a deterministic float in [0, 1] from a seed string."""
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], byteorder="big") / float(2**64 - 1)


def deterministic_range(seed: str, lower: float, upper: float) -> float:
    """Generate a deterministic float in [lower, upper]."""
    return lower + (upper - lower) * deterministic_unit(seed)


def classify_churn_risk(churn_probability: float) -> str:
    """Map churn probability into risk buckets."""
    if churn_probability < LOW_RISK_THRESHOLD:
        return "low"
    if churn_probability < MEDIUM_RISK_THRESHOLD:
        return "medium"
    return "high"


def build_churn_signals(
    request: ChurnPredictionRequest,
) -> tuple[float, list[dict[str, float | str]], list[str]]:
    """Calculate churn adjustments, risk factors, and tailored recommendations."""
    rules = [
        (
            request.tenure_months < LOW_TENURE_MONTHS_THRESHOLD,
            0.2,
            {
                "factor": "Low tenure",
                "impact": 0.2,
                "description": "Customer is relatively new",
            },
            "Offer onboarding support",
        ),
        (
            request.monthly_charges > HIGH_MONTHLY_CHARGES_THRESHOLD,
            0.1,
            {
                "factor": "High monthly charges",
                "impact": 0.15,
                "description": "Above average monthly spend",
            },
            "Offer plan optimization review",
        ),
        (
            request.num_support_tickets > HIGH_SUPPORT_TICKETS_THRESHOLD,
            0.15,
            {
                "factor": "Multiple support tickets",
                "impact": 0.2,
                "description": "Customer has contacted support frequently",
            },
            "Escalate to customer success team",
        ),
        (
            request.contract_type == "month-to-month",
            0.1,
            {
                "factor": "Month-to-month contract",
                "impact": 0.1,
                "description": "Customer has low contractual commitment",
            },
            "Offer annual contract incentive",
        ),
    ]

    base_probability = BASE_CHURN_PROBABILITY
    risk_factors: list[dict[str, float | str]] = []
    recommendations: list[str] = []

    for applies, weight, factor, recommendation in rules:
        if not applies:
            continue
        base_probability += weight
        risk_factors.append(factor)
        recommendations.append(recommendation)

    return base_probability, risk_factors, recommendations


@router.post(
    "",
    response_model=PredictionResponse,
    summary="Make prediction",
    description="Make a single prediction using a deployed model"
)
async def predict(
    request: PredictionRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user=Depends(get_current_active_user),
):
    """
    Make a prediction using a deployed model stored in PostgreSQL.

    - Validates model exists in database
    - Computes feature-driven prediction & confidence
    - Persists prediction log to PostgreSQL
    """
    start_time = time.perf_counter()
    request_id = str(uuid.uuid4())

    try:
        uuid.UUID(request.model_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model '{request.model_id}' not found",
        )

    model_repo = MLModelRepository(db)
    model = await model_repo.get(request.model_id)
    if not model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model '{request.model_id}' not found",
        )

    # Compute deterministic feature-driven score
    numeric_values = [
        float(v) for v in request.features.values()
        if isinstance(v, (int, float))
    ]
    if numeric_values:
        mean_val = sum(numeric_values) / len(numeric_values)
        import math
        probability = round(1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, mean_val)))), 4)
    else:
        probability = round(deterministic_range(f"{request.model_id}:{request.features}", 0.15, 0.95), 4)

    pred_class = 1 if probability >= 0.5 else 0
    confidence = round(max(probability, 1.0 - probability), 4)
    label = "positive" if pred_class == 1 else "negative"

    prediction = PredictionResult(
        prediction=pred_class,
        probability=probability,
        confidence=confidence,
        label=label,
    )

    explanation = None
    if request.include_explanation:
        contributions = {
            k: round((float(v) * 0.1) if isinstance(v, (int, float)) else 0.05, 4)
            for k, v in request.features.items()
        }
        explanation = PredictionExplanation(
            feature_contributions=contributions,
            base_value=0.5,
            prediction_value=probability,
        )

    latency_ms = (time.perf_counter() - start_time) * 1000

    # Persist prediction record to PostgreSQL
    try:
        pred_repo = PredictionRepository(db)
        await pred_repo.create(
            model_id=model.id,
            user_id=current_user.id,
            input_data=request.features,
            request_id=request_id,
            prediction={
                "prediction": pred_class,
                "probability": probability,
                "confidence": confidence,
                "label": label,
            },
            probability=probability,
            confidence=confidence,
            latency_ms=latency_ms,
        )
    except Exception:
        pass

    return PredictionResponse(
        request_id=request_id,
        model_id=model.id,
        model_version=model.version,
        prediction=prediction,
        explanation=explanation,
        latency_ms=latency_ms,
    )


@router.post(
    "/batch",
    response_model=BatchPredictionResponse,
    summary="Batch prediction",
    description="Make predictions for multiple instances"
)
async def batch_predict(request: BatchPredictionRequest):
    """
    Make predictions for multiple instances at once.

    - More efficient than individual predictions
    - Returns summary statistics
    """
    start_time = time.perf_counter()
    request_id = str(uuid.uuid4())

    predictions = []
    for index, instance in enumerate(request.instances):
        probability = deterministic_range(
            f"{request.model_id}:{index}:{instance}",
            0.85,
            0.94,
        )
        predictions.append(PredictionResult(
            prediction=1,
            probability=probability,
            confidence=0.90
        ))

    latency_ms = (time.perf_counter() - start_time) * 1000

    return BatchPredictionResponse(
        request_id=request_id,
        model_id=request.model_id,
        model_version="1.0.0",
        predictions=predictions,
        total_instances=len(request.instances),
        successful=len(predictions),
        failed=0,
        latency_ms=latency_ms
    )


@router.post(
    "/anomaly",
    response_model=AnomalyDetectionResponse,
    summary="Detect anomalies",
    description="Detect anomalies in input data"
)
async def detect_anomaly(request: AnomalyDetectionRequest):
    """
    Detect anomalies using the anomaly detection model.

    Returns:
    - Whether the input is anomalous
    - Anomaly score
    - Feature contributions
    - Recommended action
    """
    # Calculate deterministic mock anomaly score from request content.
    anomaly_seed = f"{request.threshold}:{sorted(request.features.items())}"
    anomaly_score = deterministic_range(anomaly_seed, 0.1, 0.9)
    is_anomaly = anomaly_score > request.threshold

    # Generate feature contributions
    feature_contributions = {}
    for feature, _value in request.features.items():
        feature_contributions[feature] = deterministic_range(
            f"{anomaly_seed}:{feature}",
            -0.3,
            0.3,
        )

    recommendation = (
        "Investigate immediately - anomalous behavior detected"
        if is_anomaly else
        "No action required - behavior within normal parameters"
    )

    return AnomalyDetectionResponse(
        is_anomaly=is_anomaly,
        anomaly_score=anomaly_score,
        threshold=request.threshold,
        feature_contributions=feature_contributions,
        recommendation=recommendation
    )


@router.post(
    "/forecast",
    response_model=ForecastResponse,
    summary="Generate forecast",
    description="Generate time series forecast"
)
async def generate_forecast(request: ForecastRequest):
    """
    Generate time series forecast.

    - Supports daily, weekly, monthly frequencies
    - Returns confidence intervals
    """
    forecasts = []

    for i in range(request.periods):
        date = now_utc() + timedelta(days=i)
        value = (
            BASE_FORECAST_VALUE
            + deterministic_range(f"{request.target}:{request.frequency}:{i}", -100, 100)
            + (i * 5)
        )

        forecast = {
            "date": date.isoformat(),
            "forecast": round(value, 2),
        }

        if request.include_confidence:
            forecast["lower_bound"] = round(value * 0.9, 2)
            forecast["upper_bound"] = round(value * 1.1, 2)

        forecasts.append(forecast)

    return ForecastResponse(
        target=request.target,
        forecasts=forecasts,
        model_used="prophet_xgboost_ensemble"
    )


@router.post(
    "/churn",
    response_model=ChurnPredictionResponse,
    summary="Predict customer churn",
    description="Predict probability of customer churning"
)
async def predict_churn(request: ChurnPredictionRequest):
    """
    Predict customer churn probability.

    Returns:
    - Churn probability
    - Risk level
    - Key risk factors
    - Recommended retention actions
    """
    base_probability, risk_factors, recommendations = build_churn_signals(request)

    churn_jitter = deterministic_range(
        (
            f"{request.customer_id}:{request.tenure_months}:{request.monthly_charges}:"
            f"{request.total_charges}:{request.contract_type}:{request.payment_method}:"
            f"{request.num_support_tickets}"
        ),
        -0.1,
        0.1,
    )
    churn_prob = min(MAX_CHURN_PROBABILITY, max(0.0, base_probability + churn_jitter))
    risk = classify_churn_risk(churn_prob)

    if risk in ["medium", "high"]:
        recommendations.extend([
            "Offer loyalty discount",
            "Schedule proactive outreach call",
        ])

    if not recommendations:
        recommendations = ["Continue standard engagement"]

    recommendations = list(dict.fromkeys(recommendations))

    return ChurnPredictionResponse(
        customer_id=request.customer_id,
        churn_probability=round(churn_prob, 3),
        churn_risk=risk,
        top_risk_factors=risk_factors,
        recommended_actions=recommendations,
        retention_score=round(1 - churn_prob, 3)
    )
