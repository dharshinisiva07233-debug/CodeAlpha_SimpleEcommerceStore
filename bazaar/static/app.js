const root = document.documentElement;
try { root.classList.toggle("dark", localStorage.theme === "dark"); } catch {}
document.getElementById("theme").onclick = () => {
  const dark = root.classList.toggle("dark");
  try { localStorage.theme = dark ? "dark" : "light"; } catch {}
};
document.querySelectorAll(".qty").forEach(i => i.onchange = () => i.form.submit());
document.querySelectorAll("[data-confirm]").forEach(f => f.onsubmit = () => confirm(f.dataset.confirm));
