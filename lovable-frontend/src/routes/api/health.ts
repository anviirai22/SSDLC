import { createFileRoute } from "@tanstack/react-router";

export const Route = createFileRoute("/api/health")({
  server: {
    handlers: {
      GET: async () => {
        const FLASK_API_URL = process.env.FLASK_API_URL || "http://localhost:5000";
        try {
          const flaskResponse = await fetch(`${FLASK_API_URL}/api/health`, {
            method: "GET",
          });

          if (flaskResponse.ok) {
            const data = await flaskResponse.json();
            return new Response(
              JSON.stringify({
                status: "healthy",
                flask_status: "connected",
                backend: data,
              }),
              { headers: { "Content-Type": "application/json" } },
            );
          }
        } catch {
          // Flask not running
        }

        return new Response(
          JSON.stringify({
            status: "degraded",
            flask_status: "disconnected",
            message: `Flask backend not running at ${FLASK_API_URL}`,
            troubleshooting: [
              "1. Run 'python app.py' in your VS Code terminal",
              "2. Check that Flask is running on port 5000",
              "3. Verify your API keys in .env file",
            ],
          }),
          { headers: { "Content-Type": "application/json" } },
        );
      },
    },
  },
});