
import re
import sympy as sp
import streamlit as st

st.set_page_config(page_title="Calculadora Matemática Final", page_icon="📘", layout="wide")

# =========================
# Símbolos
# =========================
x = sp.Symbol("x", real=True)
n = sp.Symbol("n", integer=True, positive=True)
k = sp.Symbol("k", integer=True, positive=True)

SAFE_LOCALS = {
    "x": x,
    "n": n,
    "k": k,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "exp": sp.exp,
    "log": sp.log,
    "ln": sp.log,
    "sqrt": sp.sqrt,
    "pi": sp.pi,
    "E": sp.E,
    "factorial": sp.factorial,
    "abs": sp.Abs,
}

# =========================
# Utilidades
# =========================
def normalizar(texto: str) -> str:
    s = texto.strip()

    reemplazos = {
        "sen": "sin",
        "^": "**",
        "−": "-",
        "×": "*",
        "·": "*",
        "÷": "/",
        "{": "(",
        "}": ")",
        "[": "(",
        "]": ")",
    }
    for a, b in reemplazos.items():
        s = s.replace(a, b)

    s = s.replace("...", "").replace("⋯", "")
    s = s.replace(" ", "")

    # multiplicación implícita segura
    s = re.sub(r'(\d)([A-Za-z(])', r'\1*\2', s)      # 2x -> 2*x ; 2( -> 2*(
    s = re.sub(r'(\))(\()', r'\1*\2', s)             # )( -> )*(
    s = re.sub(r'(\))([A-Za-z0-9])', r'\1*\2', s)    # )x -> )*x ; )2 -> )*2

    return s


def parsear(texto: str, extras=None):
    locales = dict(SAFE_LOCALS)
    if extras:
        locales.update(extras)
    corregida = normalizar(texto)
    expr = sp.sympify(corregida, locals=locales)
    return expr, corregida


def mostrar_parse(original: str, corregida: str):
    if original.replace(" ", "") != corregida:
        st.info(f"Entrada interpretada como: `{corregida}`")


def numero_seguro(valor):
    try:
        return sp.N(valor)
    except Exception:
        return valor


def intervalo_desde_extremos(c, R, conv_izq, conv_der):
    izq = sp.simplify(c - R)
    der = sp.simplify(c + R)
    if conv_izq and conv_der:
        return f"[{izq}, {der}]"
    if conv_izq and not conv_der:
        return f"[{izq}, {der})"
    if not conv_izq and conv_der:
        return f"({izq}, {der}]"
    return f"({izq}, {der})"


def modo_profesor(titulo, condicion_ok, correcto_texto, error_texto, detalle=""):
    st.markdown("---")
    st.markdown("## 🧑‍🏫 Modo profesor")
    st.markdown(f"### Evaluación: {titulo}")
    if condicion_ok:
        st.success("Resultado: Correcto")
        st.markdown(f"**Retroalimentación:** {correcto_texto}")
    else:
        st.error("Resultado: Necesita revisión")
        st.markdown(f"**Retroalimentación:** {error_texto}")
    if detalle:
        st.info(detalle)


def mostrar_formula(etiqueta, expr):
    st.latex(etiqueta + sp.latex(expr))


# =========================
# Interfaz
# =========================
st.title("📘 Calculadora Matemática Final")
st.write("Versión estable y clara para sucesiones, series, series de potencias y Taylor.")

with st.expander("Cómo usar la app"):
    st.markdown("""
- **Sucesiones:** usa `n`  
  Ejemplos: `1/n`, `atan(n)^3`, `n/(n+1)`

- **Series infinitas:** usa `k`  
  Ejemplos: `1/k^2`, `log(k)/(k^2)`

- **Series de potencias:** escribe `a_n` y el centro  
  Ejemplo: `1/n^2` con centro `0`

- **Taylor / Maclaurin:** usa `x`  
  Ejemplos: `sin(x)`, `exp(x)`

La app corrige:
- `sen(x)` → `sin(x)`
- `x^2` → `x**2`
- `2x` → `2*x`
""")

modulo = st.sidebar.radio(
    "Selecciona un módulo",
    ["Sucesiones", "Series infinitas", "Series de potencias", "Taylor / Maclaurin", "Guía rápida"]
)

# =========================
# SUCESIONES
# =========================
if modulo == "Sucesiones":
    st.header("Módulo 1 · Sucesiones")
    entrada = st.text_input("Ingresa a_n", "1/n")
    cantidad = st.number_input("Número de términos", min_value=3, max_value=20, value=8)

    try:
        expr, corregida = parsear(entrada, {"n": n})
        mostrar_parse(entrada, corregida)

        st.subheader("Expresión")
        mostrar_formula(r"a_n = ", expr)

        st.subheader("Primeros términos")
        terminos = [sp.simplify(expr.subs(n, i)) for i in range(1, int(cantidad) + 1)]
        st.write([str(t) for t in terminos])

        limite = sp.limit(expr, n, sp.oo)
        st.subheader("Límite")
        mostrar_formula(r"\lim_{n\to\infty} a_n = ", limite)

        conv = bool(limite.is_finite)
        if conv:
            st.success("La sucesión es convergente.")
        else:
            st.warning("La sucesión es divergente o no tiene límite finito.")

        st.markdown("## 📖 Solución tipo libro")
        if conv:
            st.markdown(f"""
Sea la sucesión

\\[
a_n = {sp.latex(expr)}
\\]

Al calcular el límite cuando \\(n\\to\\infty\\), se obtiene

\\[
\\lim_{{n\\to\\infty}} a_n = {sp.latex(limite)}
\\]

Como el límite existe y es finito, se concluye que la sucesión es **convergente**.
""")
        else:
            st.markdown(f"""
Sea la sucesión

\\[
a_n = {sp.latex(expr)}
\\]

Al analizar el límite cuando \\(n\\to\\infty\\), no se obtiene un valor finito.  
Por lo tanto, la sucesión es **divergente**.
""")

        modo_profesor(
            "Sucesión",
            conv,
            f"La sucesión converge correctamente al valor {sp.latex(limite)}.",
            "La sucesión no converge o no fue justificada correctamente.",
            "Recuerda: una sucesión converge si su límite existe y es finito."
        )

    except Exception as e:
        st.error(f"Expresión no válida: {e}")
        st.warning("Prueba con `1/n` o `atan(n)^3`.")

# =========================
# SERIES INFINITAS
# =========================
elif modulo == "Series infinitas":
    st.header("Módulo 2 · Series infinitas")
    entrada = st.text_input("Ingresa a_k", "1/k^2")

    try:
        expr, corregida = parsear(entrada, {"k": k})
        mostrar_parse(entrada, corregida)

        st.subheader("Expresión")
        st.latex(r"\sum_{k=1}^{\infty}" + sp.latex(expr))

        suma = sp.summation(expr, (k, 1, sp.oo))
        razon = sp.limit(sp.Abs(expr.subs(k, k + 1) / expr), k, sp.oo)

        st.subheader("Resultado simbólico")
        st.latex(sp.latex(suma))

        st.subheader("Criterio de la razón")
        mostrar_formula(r"\lim_{k\to\infty}\left|\frac{a_{k+1}}{a_k}\right| = ", razon)

        conv = bool(suma.is_finite)
        if conv:
            st.success("La serie converge.")
        else:
            st.warning("La serie diverge o necesita otro criterio.")

        st.markdown("## 📖 Solución tipo libro")
        if conv:
            st.markdown(f"""
Sea la serie

\\[
\\sum_{{k=1}}^{{\\infty}} {sp.latex(expr)}
\\]

Aplicando el criterio de la razón se obtiene

\\[
\\lim_{{k\\to\\infty}}\\left|\\frac{{a_{{k+1}}}}{{a_k}}\\right| = {sp.latex(razon)}
\\]

Además, el sistema reconoce que la suma converge.  
Por consiguiente, la serie es **convergente**.
""")
        else:
            st.markdown(f"""
Sea la serie

\\[
\\sum_{{k=1}}^{{\\infty}} {sp.latex(expr)}
\\]

Al aplicar el criterio de la razón se obtiene

\\[
\\lim_{{k\\to\\infty}}\\left|\\frac{{a_{{k+1}}}}{{a_k}}\\right| = {sp.latex(razon)}
\\]

Con este análisis no se garantiza una suma finita.  
Por lo tanto, la serie **diverge** o necesita otro criterio para decidirla.
""")

        modo_profesor(
            "Serie infinita",
            conv,
            "La serie fue clasificada correctamente como convergente.",
            "La serie diverge o necesita otra justificación.",
            "Revisa si el término general tiende a cero y si el criterio usado es el adecuado."
        )

    except Exception as e:
        st.error(f"Expresión no válida: {e}")
        st.warning("Prueba con `1/k^2` o `log(k)/(k^2)`.")

# =========================
# SERIES DE POTENCIAS
# =========================
elif modulo == "Series de potencias":
    st.header("Módulo 3 · Series de potencias")
    entrada_an = st.text_input("Ingresa a_n", "1/n^2")
    entrada_c = st.text_input("Centro c", "0")

    try:
        an, cor_an = parsear(entrada_an, {"n": n})
        c, cor_c = parsear(entrada_c, {"x": x})
        mostrar_parse(entrada_an, cor_an)
        mostrar_parse(entrada_c, cor_c)

        st.subheader("Serie interpretada")
        st.latex(r"\sum_{n=1}^{\infty}" + sp.latex(an) + sp.latex((x-c)**n))

        u_n = sp.simplify(an * (x-c)**n)
        razon_expr = sp.simplify((an.subs(n, n+1) * (x-c)**(n+1)) / (an * (x-c)**n))
        lim_razon = sp.simplify(sp.limit(sp.Abs(razon_expr), n, sp.oo))

        st.markdown("## 📘 Desarrollo matemático")
        st.markdown("### 1. Definición del término general")
        mostrar_formula(r"u_n = ", u_n)
        st.markdown("### 2. Criterio de la razón")
        mostrar_formula(r"\left|\frac{u_{n+1}}{u_n}\right| = ", sp.Abs(razon_expr))
        st.markdown("### 3. Cálculo del límite")
        mostrar_formula(r"\lim_{n\to\infty}\left|\frac{u_{n+1}}{u_n}\right| = ", lim_razon)

        radio = None
        try:
            coef = sp.simplify(lim_razon / sp.Abs(x-c))
            if coef.free_symbols == set() and coef != 0:
                radio = sp.simplify(1 / coef)
        except Exception:
            radio = None

        if radio is None:
            st.warning("No se pudo hallar automáticamente el radio.")
        else:
            izq = sp.simplify(c - radio)
            der = sp.simplify(c + radio)

            st.markdown("### 4. Condición de convergencia")
            st.latex(r"|x-" + sp.latex(c) + r"|<" + sp.latex(radio))
            st.markdown("### 5. Radio de convergencia")
            st.latex(r"R=" + sp.latex(radio))
            st.markdown("### 6. Intervalo abierto inicial")
            st.latex(r"(" + sp.latex(izq) + "," + sp.latex(der) + ")")

            serie_izq = sp.simplify(an * (izq-c)**n)
            serie_der = sp.simplify(an * (der-c)**n)

            st.markdown("### 7. Revisión de extremos")
            st.latex(r"x=" + sp.latex(izq) + r"\Rightarrow \sum " + sp.latex(serie_izq))
            st.latex(r"x=" + sp.latex(der) + r"\Rightarrow \sum " + sp.latex(serie_der))

            suma_izq = sp.summation(serie_izq, (n, 1, sp.oo))
            suma_der = sp.summation(serie_der, (n, 1, sp.oo))
            conv_izq = bool(suma_izq.is_finite)
            conv_der = bool(suma_der.is_finite)

            st.write(f"En x = {izq}: {'converge' if conv_izq else 'diverge o no se decide'}.")
            st.write(f"En x = {der}: {'converge' if conv_der else 'diverge o no se decide'}.")

            intervalo = intervalo_desde_extremos(c, radio, conv_izq, conv_der)
            st.success(f"Intervalo de convergencia: {intervalo}")

            st.markdown("## 📖 Solución tipo libro")
            st.markdown(f"""
Sea la serie de potencias

\\[
\\sum_{{n=1}}^{{\\infty}} {sp.latex(an)}{sp.latex((x-c)**n)}
\\]

Haciendo

\\[
u_n = {sp.latex(u_n)}
\\]

se obtiene

\\[
\\left|\\frac{{u_{{n+1}}}}{{u_n}}\\right| = {sp.latex(sp.Abs(razon_expr))}
\\]

y por tanto

\\[
\\lim_{{n\\to\\infty}}\\left|\\frac{{u_{{n+1}}}}{{u_n}}\\right| = {sp.latex(lim_razon)}
\\]

De aquí se deduce que la condición de convergencia es

\\[
|x-{sp.latex(c)}| < {sp.latex(radio)}
\\]

Por tanto, el radio de convergencia es

\\[
R = {sp.latex(radio)}
\\]

Como la serie está centrada en \\(x={sp.latex(c)}\\), primero converge en el intervalo abierto

\\[
({sp.latex(izq)}, {sp.latex(der)})
\\]

Ahora revisando extremos:
- en \\(x={sp.latex(izq)}\\), la serie {'converge' if conv_izq else 'diverge'}
- en \\(x={sp.latex(der)}\\), la serie {'converge' if conv_der else 'diverge'}

Por consiguiente, el intervalo de convergencia es

\\[
{intervalo}
\\]
""")

            modo_profesor(
                "Serie de potencias",
                True,
                f"Se obtuvo correctamente el radio R = {sp.latex(radio)} y el intervalo {intervalo}.",
                "El radio o el intervalo no fueron determinados correctamente.",
                "Recuerda revisar siempre los extremos."
            )

    except Exception as e:
        st.error(f"Expresión no válida: {e}")
        st.warning("Prueba con `1/n^2` con centro `0`.")

# =========================
# TAYLOR / MACLAURIN
# =========================
elif modulo == "Taylor / Maclaurin":
    st.header("Módulo 4 · Taylor / Maclaurin")
    entrada_f = st.text_input("Ingresa f(x)", "sin(x)")
    entrada_a = st.text_input("Punto de expansión a", "0")
    grado = st.number_input("Grado", min_value=1, max_value=12, value=5)
    entrada_eval = st.text_input("Evaluar en x =", "1")

    try:
        f, cf = parsear(entrada_f, {"x": x})
        a_val, ca = parsear(entrada_a, {"x": x})
        xv, cx = parsear(entrada_eval, {"x": x})
        mostrar_parse(entrada_f, cf)
        mostrar_parse(entrada_a, ca)
        mostrar_parse(entrada_eval, cx)

        polinomio = sp.series(f, x, a_val, int(grado) + 1).removeO()
        aprox = numero_seguro(polinomio.subs(x, xv))
        real = numero_seguro(f.subs(x, xv))
        error = numero_seguro(sp.Abs(real - aprox))

        st.markdown("## 📘 Desarrollo matemático")
        st.markdown("### 1. Función")
        mostrar_formula(r"f(x) = ", f)
        st.markdown("### 2. Polinomio de Taylor")
        st.latex(sp.latex(polinomio))
        st.markdown("### 3. Evaluación")
        st.write(f"Aproximación: {aprox}")
        st.write(f"Valor real: {real}")
        st.write(f"Error absoluto: {error}")

        st.markdown("## 📖 Solución tipo libro")
        st.markdown(f"""
Para la función

\\[
f(x) = {sp.latex(f)}
\\]

alrededor del punto \\(a={sp.latex(a_val)}\\), el polinomio de Taylor de grado {int(grado)} es

\\[
{sp.latex(polinomio)}
\\]

Al evaluar en \\(x={sp.latex(xv)}\\), se obtiene la aproximación

\\[
{aprox}
\\]

mientras que el valor real es

\\[
{real}
\\]

Por lo tanto, el error absoluto es

\\[
{error}
\\]
""")

        modo_profesor(
            "Taylor / Maclaurin",
            True if abs(float(error)) < 0.1 else False,
            "La aproximación es aceptable y el desarrollo es correcto.",
            "La aproximación puede mejorarse aumentando el grado del polinomio.",
            f"Error absoluto obtenido: {error}"
        )

    except Exception as e:
        st.error(f"Expresión no válida: {e}")
        st.warning("Prueba con `sin(x)` o `exp(x)`.")

# =========================
# GUÍA RÁPIDA
# =========================
elif modulo == "Guía rápida":
    st.header("Guía rápida de ingreso")
    st.markdown("""
### Ejemplos útiles para tu guía

**Sucesiones**
- `atan(n)^3`
- `(exp(n)-exp(-n))/(exp(n)+exp(-n))`

**Series infinitas**
- `1/(k^2+1)`
- `log(k)/(k^2)`
- `10^(2*k)/factorial(2*k-1)`
- `(-1)^(k+1)*k/(3*k-1)`

**Series de potencias**
- `a_n = (-1)^n/(n+1)` con centro `3`
- `a_n = log(n+1)/(n*3^n)` con centro `-2`
- `a_n = 1/n^2` con centro `0`

**Taylor**
- `sin(x)` con centro `pi/3`
- `exp(x)`
""")
