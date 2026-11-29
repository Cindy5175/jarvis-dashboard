def mostrar_orbe_jarvis(altura: int = 520):
    html_orbe = """
    <div style="background: radial-gradient(circle at 50% 42%, #0c1f3d 0%, #060d1c 65%, #030711 100%); height: 480px; border-radius: 16px; display: flex; flex-direction: column; align-items: center; justify-content: center; font-family: monospace; color: #00f3ff; overflow: hidden;">
      <div style="font-size: 0.75rem; letter-spacing: 3px; opacity: 0.65; margin-bottom: 8px;">J.A.R.V.I.S. // NUCLEO DE PARTICULAS</div>
      <canvas id="orbCanvas" width="380" height="380" style="max-width: 90%; max-height: 360px;"></canvas>
      <div style="display: flex; gap: 8px; margin-top: 8px;">
        <button onclick="setModo('reposo')" style="background: rgba(0,243,255,0.12); border: 1px solid rgba(0,243,255,0.5); color: #00f3ff; padding: 5px 12px; border-radius: 16px; cursor: pointer; font-family: monospace;">REPOSO</button>
        <button onclick="setModo('escuchando')" style="background: rgba(0,243,255,0.12); border: 1px solid rgba(0,243,255,0.5); color: #00f3ff; padding: 5px 12px; border-radius: 16px; cursor: pointer; font-family: monospace;">ESCUCHANDO</button>
        <button onclick="setModo('hablando')" style="background: rgba(0,243,255,0.12); border: 1px solid rgba(0,243,255,0.5); color: #00f3ff; padding: 5px 12px; border-radius: 16px; cursor: pointer; font-family: monospace;">HABLANDO</button>
      </div>
    </div>
    <script>
      const canvas = document.getElementById("orbCanvas");
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height, CX = W / 2, CY = H / 2, R = 135;
      let modo = "reposo", t = 0;
      function setModo(m) { modo = m; }

      const particulas = Array.from({ length: 700 }, () => ({
        baseAngle: Math.random() * Math.PI * 2,
        baseRad: Math.pow(Math.random(), 0.55) * (R - 8),
        phase: Math.random() * Math.PI * 2,
        speed: 0.4 + Math.random() * 1.1,
        size: 0.9 + Math.random() * 1.5,
        amber: Math.random() < 0.28
      }));

      function animar() {
        t += modo === "hablando" ? 0.055 : (modo === "escuchando" ? 0.032 : 0.018);
        const amp = modo === "hablando" ? 20 : (modo === "escuchando" ? 12 : 7);
        ctx.clearRect(0, 0, W, H);

        for (const p of particulas) {
          const f1 = Math.sin(p.baseAngle * 2.5 + t * p.speed + p.phase);
          const f2 = Math.cos(p.baseRad * 0.04 - t * 1.3 + p.phase);
          const ang = p.baseAngle + f1 * 0.25 + t * 0.15;
          const rad = Math.min(R - 5, Math.max(4, p.baseRad + (f1 + f2) * amp));
          const x = CX + Math.cos(ang) * rad;
          const y = CY + Math.sin(ang) * rad;
          const brillo = 0.35 + 0.55 * (0.5 + 0.5 * Math.sin(t * 2 + p.phase));
          ctx.fillStyle = p.amber ? `rgba(255, 174, 82, ${brillo.toFixed(2)})` : `rgba(82, 245, 255, ${brillo.toFixed(2)})`;
          ctx.beginPath();
          ctx.arc(x, y, p.size, 0, Math.PI * 2);
          ctx.fill();
        }

        ctx.strokeStyle = "rgba(180, 248, 255, 0.5)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.arc(CX, CY, R, 0, Math.PI * 2);
        ctx.stroke();

        ctx.strokeStyle = modo === "hablando" ? "rgba(255, 183, 77, 0.85)" : "rgba(0, 243, 255, 0.85)";
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(CX, CY, R, t * 0.9, t * 0.9 + 1.3);
        ctx.stroke();

        requestAnimationFrame(animar);
      }
      animar();
    </script>
    """
    components.html(html_orbe, height=altura, scrolling=False)
