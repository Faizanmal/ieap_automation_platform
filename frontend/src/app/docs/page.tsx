import Link from "next/link";
import { Brain, ArrowLeft, ExternalLink, Terminal, Shield, Zap } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function DocsPage() {
  const apiUrl = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");

  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-4xl mx-auto px-6 py-12 space-y-8">
        <div className="flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2 font-semibold">
            <Brain className="h-6 w-6" />
            <span>IEAP Documentation</span>
          </Link>
          <Link href="/">
            <Button variant="outline" size="sm">
              <ArrowLeft className="mr-2 h-4 w-4" />
              Back to Home
            </Button>
          </Link>
        </div>

        <div className="space-y-2">
          <h1 className="text-3xl font-bold tracking-tight">Developer Documentation</h1>
          <p className="text-muted-foreground">
            Quick reference for integrating with the IEAP REST API, ML inference engine, and real-time WebSocket streams.
          </p>
        </div>

        <div className="grid gap-4 md:grid-cols-3">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Shield className="h-4 w-4" />
                Authentication
              </CardTitle>
              <CardDescription>JWT Bearer & Google OAuth2</CardDescription>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              Obtain tokens via <code className="text-foreground">POST /api/v1/auth/login</code> and pass <code className="text-foreground">Authorization: Bearer &lt;token&gt;</code>.
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Zap className="h-4 w-4" />
                Predictions API
              </CardTitle>
              <CardDescription>Real-time & batch inference</CardDescription>
            </CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              Send feature payloads to <code className="text-foreground">POST /api/v1/predictions</code> with a registered <code className="text-foreground">model_id</code>.
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <Terminal className="h-4 w-4" />
                Interactive OpenAPI
              </CardTitle>
              <CardDescription>Swagger & ReDoc</CardDescription>
            </CardHeader>
            <CardContent>
              <a href={`${apiUrl}/api/docs`} target="_blank" rel="noreferrer">
                <Button size="sm" className="w-full">
                  Open API Docs
                  <ExternalLink className="ml-2 h-4 w-4" />
                </Button>
              </a>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
