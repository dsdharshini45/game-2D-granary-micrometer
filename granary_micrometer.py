
function act(){aud();if(menu)startLevel(Math.min(save.unlocked,LV.length)-1);else release();}

cv.addEventListener('pointerdown',e=>{
 aud();const p=pos(e);
 if(menu){CARDS.forEach((c,i)=>{if(i<save.unlocked&&p.x>c.x&&p.x<c.x+c.w&&p.y>c.y&&p.y<c.y+c.h)startLevel(i);});return;}
 if(S.state==='pause'){pause();return;}
 if(p.y>=PY){pick(p);drag=p.x;cv.setPointerCapture(e.pointerId);}else if(S.state!=='roll')release();
});
cv.addEventListener('pointermove',e=>{if(drag===null)return;const p=pos(e);turn((p.x-drag)/(keys.Shift?160:40));drag=p.x;});
cv.addEventListener('pointerup',()=>drag=null);
cv.addEventListener('pointercancel',()=>drag=null);
cv.addEventListener('lostpointercapture',()=>drag=null);
addEventListener('blur',()=>{drag=null;keys={};});

document.addEventListener('visibilitychange',()=>{
 if(document.hidden&&!menu&&(S.state==='ready'||S.state==='roll')){S.prev=S.state;S.state='pause';S.autoPaused=true;drag=null;keys={};}
});

cv.addEventListener('wheel',e=>{if(menu)return;e.preventDefault();turn(e.deltaY<0?.05:-.05);},{passive:false});

const K=e=>e.key.length>1?e.key:e.key.toLowerCase();
addEventListener('keydown',e=>{
 const k=K(e);keys[k]=true;aud();
 if(k==='Enter'){act();return;}
 if(menu)return;
 const n=S.d.b.length;
 if(k===' '){e.preventDefault();release();}
 else if(k==='r')load(L);
 else if(k==='p')pause();
 else if(k==='m')mute();
 else if(k==='Escape')menu=true;
 else if(k==='Tab'){e.preventDefault();selectDial(S.sel+1);}
 else if(k==='ArrowUp')selectDial(S.sel-1);
 else if(k==='ArrowDown')selectDial(S.sel+1);
 else if(+k>=1&&+k<=n)selectDial(+k-1);
 if(k.startsWith('Arrow'))e.preventDefault();
});
addEventListener('keyup',e=>delete keys[K(e)]);

function mute(){muted=!muted;try{localStorage.setItem('granaryMuted',String(muted));}catch(e){}document.getElementById('mu').textContent='Sound: '+(muted?'Off':'On');}

const hold=(id,dir)=>{
 const b=document.getElementById(id);let iv;
 const st=e=>{e.preventDefault();aud();if(!menu){turn(dir*.1);iv=setInterval(()=>turn(dir*.06),50);}};
 const en=()=>clearInterval(iv);
 b.addEventListener('pointerdown',st);
 ['pointerup','pointerleave','pointercancel'].forEach(t=>b.addEventListener(t,en));
};
hold('bl',-1);hold('br',1);

document.getElementById('nx').onclick=()=>{if(!menu)selectDial(S.sel+1);};
document.getElementById('go').onclick=act;
document.getElementById('ps').onclick=pause;
document.getElementById('mu').onclick=mute;
document.getElementById('mu').textContent='Sound: '+(muted?'Off':'On');
document.getElementById('rs').onclick=()=>{if(!menu)load(L);};
document.getElementById('mn').onclick=()=>{menu=true;};

load(0);lastPhase=phase();requestAnimationFrame(loop);
</script>
</body>
</html>"""


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        data = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def main():
    socketserver.TCPServer.allow_reuse_address = True
    for port in range(8686, 8700):
        try:
            server = socketserver.ThreadingTCPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        raise SystemExit("No free port found.")

    url = f"http://127.0.0.1:{port}"
    print(f"Granary Micrometer running at {url} (Ctrl+C to quit)")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBye!")


if __name__ == "__main__":
    main()