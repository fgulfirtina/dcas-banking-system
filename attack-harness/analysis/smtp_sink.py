#!/usr/bin/env python3
"""
Minimal, dependency-free local SMTP SINK for EXPERIMENT B.

GreenMail / aiosmtpd are unavailable in this offline environment, so this is the
task's allowed fallback ("yerel dummy SMTP sunucusu"): a threaded socket server
that speaks just enough SMTP for Spring's JavaMailSender to deliver a message and
get a 250, then discards it. It runs on localhost so real delivery latency is a
LAN/loopback SMTP dialog (< 100 ms), replacing the 2.131 s public-Gmail path.

Config the app against it with:
  --dcas.experiment.mail-sink=false            (disable the no-op sender)
  --spring.mail.host=localhost --spring.mail.port=2525
  --spring.mail.properties.mail.smtp.auth=false
  --spring.mail.properties.mail.smtp.starttls.enable=false
  --spring.mail.properties.mail.smtp.starttls.required=false

Delivery latency itself is read from the app's own DCAS_EMAIL_SEND_MS marker (the
wall time of javaMailSender.send()), i.e. exactly how the Gmail p50=2.131 s was
obtained. This sink also records a per-message receive timestamp for cross-check.
"""
import argparse, socket, threading, time, os

def handle(conn, addr, log_lock, logf):
    try:
        conn.sendall(b"220 localhost DCAS-sink ESMTP\r\n")
        f = conn.makefile("rb")
        in_data = False
        while True:
            line = f.readline()
            if not line:
                break
            if in_data:
                # consume until lone "." terminator
                if line.strip() == b".":
                    in_data = False
                    conn.sendall(b"250 OK queued\r\n")
                continue
            cmd = line.strip().upper()
            if cmd.startswith(b"EHLO") or cmd.startswith(b"HELO"):
                conn.sendall(b"250-localhost\r\n250 OK\r\n")
            elif cmd.startswith(b"MAIL"):
                conn.sendall(b"250 OK\r\n")
            elif cmd.startswith(b"RCPT"):
                conn.sendall(b"250 OK\r\n")
            elif cmd.startswith(b"DATA"):
                conn.sendall(b"354 End data with <CR><LF>.<CR><LF>\r\n")
                in_data = True
            elif cmd.startswith(b"RSET"):
                conn.sendall(b"250 OK\r\n")
            elif cmd.startswith(b"NOOP"):
                conn.sendall(b"250 OK\r\n")
            elif cmd.startswith(b"QUIT"):
                conn.sendall(b"221 Bye\r\n")
                break
            else:
                conn.sendall(b"250 OK\r\n")
        if logf:
            with log_lock:
                logf.write(f"{time.time():.6f} msg from {addr}\n"); logf.flush()
    except Exception:
        pass
    finally:
        try: conn.close()
        except Exception: pass

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=2525)
    ap.add_argument("--log", default="")
    a = ap.parse_args()
    logf = open(a.log, "a") if a.log else None
    log_lock = threading.Lock()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((a.host, a.port)); s.listen(256)
    print(f"SMTP sink listening on {a.host}:{a.port}  pid={os.getpid()}", flush=True)
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle, args=(conn, addr, log_lock, logf), daemon=True).start()

if __name__ == "__main__":
    main()
