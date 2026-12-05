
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
            margin-bottom: 10px;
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
            background: #111936;
            display: block;
            margin: 20px auto;
        }
    </style>
</head>

<body>

    <h1>G0686 - Granary Micrometer</h1>

    <p>
        Dial the micrometers, calibrate the bridges
        and guide the marble safely.
    </p>

    <canvas id="gameCanvas"
            width="1920"
            height="1080">
    </canvas>

    <script>
        const canvas = document.getElementById("gameCanvas");
        const ctx = canvas.getContext("2d");

        ctx.scale(2, 2);

        function drawGame() {

            ctx.fillStyle = "#0a0e2a";
            ctx.fillRect(0, 0, 960, 540);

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

            // Draw the grain elevator structures

            for (let i = 0; i < 6; i++) {

                let x = 60 + i * 145;

                ctx.fillStyle = "#26345c";

                ctx.fillRect(
                    x,
                    200,
                    75,
                    250
                );

                ctx.fillStyle = "#40517d";

                ctx.fillRect(
                    x + 10,
                    220,
                    55,
                    8
                );
            }

            ctx.fillStyle = "#f5b942";

            ctx.font = "20px Arial";

            ctx.fillText(
                "Game Development - Stage 1",
                480,
                490
            );
        }

        drawGame();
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
