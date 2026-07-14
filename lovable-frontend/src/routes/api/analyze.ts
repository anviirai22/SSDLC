// src/routes/api/analyze.ts
// TAMAC Framework - Proxy to Flask Backend

import { createFileRoute } from "@tanstack/react-router";

type Severity = "Critical" | "High" | "Medium" | "Low";
type Stride =
  | "Spoofing"
  | "Tampering"
  | "Repudiation"
  | "Information Disclosure"
  | "Denial of Service"
  | "Elevation of Privilege";

interface Threat {
  id: string;
  severity: Severity;
  category: Stride;
  description: string;
  source: "Both Models" | "Gemini Only" | "NVIDIA Only";
}

interface Requirement {
  id: string;
  text: string;
}

interface AnalysisResponse {
  success: boolean;
  results?: {
    high_confidence: Threat[];
    low_confidence: Threat[];
    requirements: Requirement[];
  };
  stats?: {
    total_threats: number;
    high_confidence: number;
    low_confidence: number;
  };
  error?: string;
}

export const Route = createFileRoute("/api/analyze")({
  server: {
    handlers: {
      POST: async ({ request }) => {
        const FLASK_API_URL = process.env.FLASK_API_URL || "http://localhost:5000";
        console.log("📡 Lovable API: Received request");

        let body: { story?: string; criteria?: string[] } = {};
        try {
          body = await request.json();
        } catch {
          console.error("❌ Invalid JSON received");
          return new Response(
            JSON.stringify({
              success: false,
              error: "Invalid JSON. Please provide a valid request body.",
            }),
            { status: 400, headers: { "Content-Type": "application/json" } },
          );
        }

        const story = (body.story ?? "").toString().slice(0, 5000);
        const criteria = Array.isArray(body.criteria)
          ? body.criteria.map((c) => String(c).slice(0, 1000)).filter(Boolean)
          : [];

        console.log(`📝 Story: ${story.slice(0, 100)}...`);
        console.log(`📝 Criteria: ${criteria.length} items`);

        if (!story.trim()) {
          console.error("❌ No story provided");
          return new Response(
            JSON.stringify({
              success: false,
              error: "Story is required. Please enter a user story.",
            }),
            { status: 400, headers: { "Content-Type": "application/json" } },
          );
        }

        try {
          console.log(`🔗 Calling Flask backend at: ${FLASK_API_URL}/api/analyze`);

          const flaskResponse = await fetch(`${FLASK_API_URL}/api/analyze`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ story, criteria }),
          });

          console.log(`📊 Flask response status: ${flaskResponse.status}`);

          if (!flaskResponse.ok) {
            let errorDetail = "";
            try {
              const errorData = await flaskResponse.json();
              errorDetail = errorData.error || errorData.message || "";
            } catch {
              errorDetail = await flaskResponse.text();
            }

            console.error(`❌ Flask error: ${flaskResponse.status} - ${errorDetail}`);

            return new Response(
              JSON.stringify({
                success: false,
                error: `Flask backend error (${flaskResponse.status})`,
                details: errorDetail || `Status: ${flaskResponse.status}`,
                hint: "Make sure your Flask backend is running at " + FLASK_API_URL,
              }),
              {
                status: flaskResponse.status,
                headers: { "Content-Type": "application/json" },
              },
            );
          }

          const data: AnalysisResponse = await flaskResponse.json();
          console.log(`✅ Analysis complete: ${data.stats?.total_threats || 0} threats found`);

          return new Response(
            JSON.stringify({
              success: true,
              results: data.results || {
                high_confidence: [],
                low_confidence: [],
                requirements: [],
              },
              stats: data.stats || {
                total_threats: 0,
                high_confidence: 0,
                low_confidence: 0,
              },
            }),
            { headers: { "Content-Type": "application/json" } },
          );
        } catch (error) {
          const errorMessage = error instanceof Error ? error.message : String(error);
          console.error(`❌ Connection error: ${errorMessage}`);

          return new Response(
            JSON.stringify({
              success: false,
              error: "Failed to connect to Flask backend",
              details: errorMessage,
              hint: `Make sure your Flask backend is running at ${FLASK_API_URL}`,
              troubleshooting: [
                "1. Run 'python app.py' in your VS Code terminal",
                "2. Check that Flask is running on port 5000",
                "3. Verify your API keys in .env file",
                "4. Check for CORS issues - Flask should have CORS enabled",
              ],
            }),
            { status: 503, headers: { "Content-Type": "application/json" } },
          );
        }
      },
    },
  },
});