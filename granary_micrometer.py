
import http.server
import socketserver
import threading
import webbrowser

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Granary Micrometer</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        body {
            margin: 0;
            padding: 20px;
            background: #080b1c;
            color: white;
            font-family: Arial, sans-serif;
            text-align: center;
        }

        h1 {
            color: #f5b942;
        }

        p {
            color: #9ca3af;
        }

        canvas {
            width: 100%;
            max-width: 960px;
            height: auto;
            border: 2px solid #26304f;
            border-radius: 12px;
            display: block;
            margin: 20px auto;
        }
    </style>
</head>

<body>

    <h1>G0686 - Granary Micrometer</h1>

    <p>Dial the micrometers, calibrate the bridges
       and guide the marble safely.</p>

    <canvas id="gameCanvas" width="1920" height="1080">
    </canvas>

    <script>
        const canvas = document.getElementById("gameCanvas");
        const ctx = canvas.getContext("2d");

        ctx.scale(2, 2);

        const W = 960;
        const H = 540;

        // Generate stars
        const stars = [];

        for (let i = 0; i < 110; i++) {
            stars.push({
                x: Math.random() * W,
                y: Math.random() * 350,
                size: Math.random() * 1.5 + 0.3,
                speed: Math.random() * 0.8 + 0.2,
                alpha: Math.random()
            });
        }

        let time = 0;

        function drawBackground() {

            const gradient = ctx.createLinearGradient(
                0, 0, 0, H
            );

            gradient.addColorStop(0, "#0a0e2a");
            gradient.addColorStop(0.55, "#1b1442");
            gradient.addColorStop(1, "#0c1226");

            ctx.fillStyle = gradient;
            ctx.fillRect(0, 0, W, H);

            // Animated stars
            stars.forEach(star => {

                star.alpha = 0.35 +
                    0.35 * Math.sin(time * star.speed);

                ctx.globalAlpha = star.alpha;
                ctx.fillStyle = "#ffffff";

                ctx.beginPath();

                ctx.arc(
                    star.x,
                    star.y,
                    star.size,
                    0,
                    Math.PI * 2
                );

                ctx.fill();

            });

            ctx.globalAlpha = 1;

            // Glowing golden planet
            const planet = ctx.createRadialGradient(
                835, 75, 5,
                850, 90, 60
            );

            planet.addColorStop(0, "#fcd34d");
            planet.addColorStop(1, "#92400e");

            ctx.globalAlpha = 0.8;
            ctx.fillStyle = planet;

            ctx.beginPath();
            ctx.arc(850, 86, 46, 0, Math.PI * 2);
            ctx.fill();

            ctx.globalAlpha = 1;
        }

        function drawElevators() {

            for (let i = 0; i < 7; i++) {

                let x = 40 + i * 140;

                const gradient = ctx.createLinearGradient(
                    x, 0, x + 60, 0
                );

                gradient.addColorStop(0, "#1a2244");
                gradient.addColorStop(0.5, "#2f3c70");
                gradient.addColorStop(1, "#1a2244");

                ctx.globalAlpha = 0.8;
                ctx.fillStyle = gradient;

                ctx.beginPath();
                ctx.roundRect(
                    x,
                    60 + (i % 3) * 14,
                    60,
                    300,
                    8
                );

                ctx.fill();

                ctx.fillStyle = "#0a1030";

                for (let y = 96; y < 358; y += 46) {
                    ctx.fillRect(x, y, 60, 3);
                }
            }

            ctx.globalAlpha = 1;
        }

        function drawGame() {

            drawBackground();

            drawElevators();

            ctx.fillStyle = "#f5b942";
            ctx.font = "bold 32px Arial";
            ctx.textAlign = "center";

            ctx.fillText(
                "GRANARY MICROMETER",
                480,
                100
            );

            ctx.fillStyle = "#8c97b5";
            ctx.font = "18px Arial";

            ctx.fillText(
                "Welcome to the Grain Elevator",
                480,
                145
            );

            ctx.fillStyle = "#f5b942";
            ctx.font = "20px Arial";

            ctx.fillText(
                "Game Development - Stage 2",
                480,
                490
            );
        }

        function animate() {

            time += 0.02;

            drawGame();

            requestAnimationFrame(animate);
        }

        animate();

    </script>

</body>
</html>
"""


class Handler(http.server.BaseHTTPRequestHandler):

    def do_GET(self):

        data = HTML.encode("utf-8")

        self.send_response(200)

        self.send_header(
            "Content-Type",
            "text/html; charset=utf-8"
        )

        self.send_header(
            "Content-Length",
            str(len(data))
        )

        self.end_headers()

        self.wfile.write(data)

    def log_message(self, *args):
        pass


def main():

    socketserver.TCPServer.allow_reuse_address = True

    server = socketserver.ThreadingTCPServer(
        ("127.0.0.1", 8686),
        Handler
    )

    url = "http://127.0.0.1:8686"

    print("Granary Micrometer running at", url)

    threading.Timer(
        0.6,
        lambda: webbrowser.open(url)
    ).start()

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        print("Game stopped.")
        server.server_close()


if __name__ == "__main__":
    main()
