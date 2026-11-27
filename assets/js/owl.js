// Scroll cue: fade it out once the visitor has started scrolling.
(() => {
  const cue = document.querySelector(".scroll-cue");
  if (!cue) return;
  const update = () => cue.classList.toggle("is-hidden", window.scrollY > 60);
  window.addEventListener("scroll", update, { passive: true });
  update();
})();

// The owl in the hero logo: looks at the orange i-dot by default,
// follows the pointer on devices with a mouse, and blinks now and then.
(() => {
  const logo = document.querySelector(".hero-logo .logo");
  if (!logo) return;
  const owl = logo.querySelector(".owl");
  const eyes = logo.querySelector(".owl-eyes");
  const pupils = logo.querySelector(".owl-pupils");
  if (!owl || !eyes || !pupils) return;

  const REST = { x: 14, y: -16 }; // gaze at the i-dot (owl units)
  const MAX = 30; // how far the pupils may travel inside the eye
  const RANGE = 420; // px from the owl at which the gaze reaches MAX

  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  let target = { ...REST };
  const current = { ...REST };
  let frame = 0;

  const render = () =>
    pupils.setAttribute("transform", `translate(${current.x.toFixed(2)} ${current.y.toFixed(2)})`);
  render();
  if (reduced.matches) return;

  const step = () => {
    current.x += (target.x - current.x) * 0.16;
    current.y += (target.y - current.y) * 0.16;
    render();
    const settled = Math.abs(target.x - current.x) < 0.05 && Math.abs(target.y - current.y) < 0.05;
    frame = settled ? 0 : requestAnimationFrame(step);
  };
  const lookAt = (t) => {
    target = t;
    if (!frame) frame = requestAnimationFrame(step);
  };

  if (window.matchMedia("(pointer: fine)").matches) {
    window.addEventListener(
      "pointermove",
      (e) => {
        const r = eyes.getBoundingClientRect();
        const dx = e.clientX - (r.left + r.width / 2);
        const dy = e.clientY - (r.top + r.height / 2);
        const d = Math.hypot(dx, dy) || 1;
        const k = Math.min(1, d / RANGE);
        lookAt({ x: (dx / d) * MAX * k, y: (dy / d) * MAX * k });
      },
      { passive: true }
    );
    document.documentElement.addEventListener("pointerleave", () => lookAt({ ...REST }));
  }

  const blink = () => eyes.classList.add("is-blinking");
  eyes.addEventListener("animationend", () => eyes.classList.remove("is-blinking"));
  owl.addEventListener("pointerenter", blink);

  setTimeout(blink, 1300);
  const idle = () =>
    setTimeout(() => {
      if (!document.hidden) blink();
      idle();
    }, 3500 + Math.random() * 5500);
  idle();
})();
