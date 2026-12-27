import Link from "next/link";
import { Brain, ArrowLeft } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-3xl mx-auto px-6 py-12 space-y-8">
        <div className="flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2 font-semibold">
            <Brain className="h-6 w-6" />
            <span>IEAP</span>
          </Link>
          <Link href="/">
            <Button variant="outline" size="sm">
              <ArrowLeft className="mr-2 h-4 w-4" />
              Back to Home
            </Button>
          </Link>
        </div>

        <div className="space-y-6">
          <h1 className="text-3xl font-bold tracking-tight">Privacy Policy</h1>
          <p className="text-sm text-muted-foreground">Last updated: December 2026</p>

          <section className="space-y-2">
            <h2 className="text-xl font-semibold">1. Information We Collect</h2>
            <p className="text-muted-foreground leading-relaxed">
              We collect account information you provide (email address, username) as well as operational telemetry and ML prediction logs required to deliver platform functionality.
            </p>
          </section>

          <section className="space-y-2">
            <h2 className="text-xl font-semibold">2. How We Protect Your Data</h2>
            <p className="text-muted-foreground leading-relaxed">
              Passwords are salted and hashed with Argon2/bcrypt. All API traffic is encrypted in transit via TLS/HTTPS, and administrative access is restricted via role-based access control (RBAC).
            </p>
          </section>

          <section className="space-y-2">
            <h2 className="text-xl font-semibold">3. Data Retention</h2>
            <p className="text-muted-foreground leading-relaxed">
              We retain account and operational data only as long as necessary to provide the service or comply with legal obligations.
            </p>
          </section>
        </div>
      </div>
    </div>
  );
}
