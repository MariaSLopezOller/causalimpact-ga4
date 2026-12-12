"""Prepara la entrada de Blogger (EN y ES), los títulos, los posts de LinkedIn y el gráfico, desde el borrador del blog."""
import json, re, os, markdown
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = r"C:/Users/maria/jobsagent2026/blog/borradores/causalimpact-r-vs-python-wrappers.md"
OUT = r"C:/Users/maria/jobsagent2026/blog/publicar-causalimpact"
os.makedirs(OUT, exist_ok=True)

# Gráfico: estimación e intervalo del 95 % por librería, frente a la verdad
res = json.load(open("results/results.json"))
libs = ["R CausalImpact", "pycausalimpact", "tfcausalimpact"]
for lang, (t_eff, t_pla, truth, xl, title) in {
    "en": ("Series with a +10 % lift", "Placebo (no lift)", "truth", "Estimated relative effect, 95 % interval",
           "Same data, three engines"),
    "es": ("Serie con +10 %", "Placebo (sin efecto)", "verdad", "Efecto relativo estimado, intervalo del 95 %",
           "Mismos datos, tres motores"),
}.items():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharey=True)
    for ax, case, sub, true in [(axes[0], "effect", t_eff, 10), (axes[1], "placebo", t_pla, 0)]:
        for k, lib in enumerate(libs):
            d = res[f"{lib}|{case}"]
            ax.errorbar(d["rel"] * 100, k, xerr=[[100 * (d["rel"] - d["lo"])], [100 * (d["hi"] - d["rel"])]],
                        fmt="o", color="#2f6fd6", ecolor="#2f6fd6", capsize=4, ms=7)
            ax.annotate(f"p = {d['p']:.3f}", (d["hi"] * 100, k), xytext=(6, -3), textcoords="offset points", fontsize=9, color="#555")
        ax.axvline(true, color="#d6336c", ls="--", lw=1.5)
        ax.text(true, 2.45, truth, color="#d6336c", ha="center", fontsize=9)
        ax.set_title(sub, fontsize=11); ax.set_xlabel(xl, fontsize=9)
        ax.grid(axis="x", alpha=0.3); ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_yticks(range(3)); axes[0].set_yticklabels(libs); axes[0].set_ylim(-0.5, 2.7); axes[0].invert_yaxis()
    axes[1].set_xlim(-3, 3.5)
    fig.suptitle(title, fontsize=12, x=0.02, ha="left")
    fig.tight_layout(); fig.savefig(f"{OUT}/causalimpact-comparison-{lang}.png", dpi=150); plt.close(fig)

# Textos: secciones del borrador
s = open(SRC, encoding="utf-8").read()
part = lambda start, end: s.split(start, 1)[1].split(end, 1)[0].strip().strip("-").strip()
en = part("## Entrada del blog (inglés)", "## Entrada del blog (castellano)")
es = part("## Entrada del blog (castellano)", "## Post de LinkedIn (inglés)")
li_en = s.split("## Post de LinkedIn (inglés)", 1)[1].strip()

def to_html(md_text, lang):
    title = re.match(r"### (.+)", md_text).group(1)
    body = md_text.split("\n", 1)[1].strip()
    # las secciones del borrador son ####; en Blogger van como <h2>
    body = re.sub(r"^#### ", "## ", body, flags=re.M)
    html = markdown.markdown(body, extensions=["tables"])
    img = (f'<p><img src="PEGAR-AQUI-URL-IMAGEN-{lang.upper()}" alt="{"Estimates and 95% intervals from the three libraries against the true effect" if lang == "en" else "Estimaciones e intervalos del 95 % de las tres librerías frente al efecto real"}" style="max-width:100%"/></p>')
    # el gráfico va justo después de la tabla de resultados
    k = html.rfind("</table>") + len("</table>")
    html = html[:k] + "\n" + img + html[k:]
    repo = ('<p>' + ("The notebook, with R and both Python libraries in one place: " if lang == "en" else "El notebook, con R y las dos librerías de Python en el mismo sitio: ")
            + '<a href="PEGAR-AQUI-URL-GITHUB">GitHub</a>.</p>')
    html = html.replace("<table>", '<table style="border-collapse:collapse" border="1" cellpadding="6">')
    # Mermaid: los diagramas se dibujan en el navegador (blog con fondo negro: tema oscuro)
    mermaid = ('<script type="module">import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";'
               'mermaid.initialize({startOnLoad:true,theme:"dark"});</script>')
    if 'class="mermaid"' in html:
        html += "\n" + mermaid
    return title, html + "\n" + repo

for lang, md_text in [("en", en), ("es", es)]:
    title, html = to_html(md_text, lang)
    open(f"{OUT}/causalimpact-{lang}-titulo.txt", "w", encoding="utf-8").write(title + "\n")
    open(f"{OUT}/causalimpact-{lang}.html", "w", encoding="utf-8").write(html + "\n")
open(f"{OUT}/causalimpact-linkedin-en.txt", "w", encoding="utf-8").write(li_en.replace("[enlace a GitHub cuando esté publicado]", "PEGAR-AQUI-URL-GITHUB") + "\n")
print("ok:", sorted(os.listdir(OUT)))
