# Sesgo de heterogeneidad con ρ = 0

Notación de `teoria/definiciones.md`. Estados transitorios `START` = 0 y canales; absorbentes `CONV`, `NULL`.
Tipos k = 1..K con pesos w_k > 0 (Σ w_k = 1) y matrices P_k. El canal eliminado es c ≠ `START`.

- v_k(i): visitas esperadas a i bajo P_k desde `START` (fila de `START` de N_k = (I − Q_k)⁻¹).
- P^{(c)}: la matriz P con la fila de c mandada entera a `NULL` (la operación de RE_null).
- u_k(i): visitas esperadas a i bajo P_k^{(c)}. Para i ≠ c son las **visitas a i que ocurren antes de la primera
  visita a c** (las "visitas que no pasan por c"); u_k(c) es la probabilidad de llegar alguna vez a c.
  Siempre u_k(i) ≤ v_k(i), y la diferencia v_k(i) − u_k(i) son las visitas a i **después** de haber pasado por c.
- p̄ = Σ_k w_k p(P_k): conversión real de la población.

## 1. Lema de flujos (la cadena agregada conserva visitas y conversiones)

**Operador de agregación.** Para una familia (P_k, w_k), sea V(i) = Σ_k w_k v_k(i) y

  Agr(P, w)(i,·) = Σ_k w_k v_k(i) P_k(i,·) / V(i)   si V(i) > 0,   y la fila va a `NULL` si V(i) = 0.

La cadena agregada de `teoria/definiciones.md` es P̄ = Agr(P, w).

**Lema 1.** Sea A = Agr(P, w). Entonces (a) las visitas esperadas de A desde `START` son V, y (b) p(A) = Σ_k w_k p(P_k).

*Demostración.* Para cada tipo, la fila de `START` de N_k = I + N_k Q_k dice que, para todo transitorio j,

  v_k(j) = 1[j = START] + Σ_i v_k(i) P_k(i, j).

Multiplicando por w_k y sumando en k:

  V(j) = 1[j = START] + Σ_i Σ_k w_k v_k(i) P_k(i, j) = 1[j = START] + Σ_i V(i) A(i, j),

porque, por la definición de A, Σ_k w_k v_k(i) P_k(i,·) = V(i) A(i,·) (también cuando V(i) = 0: ambos lados son 0).
Es decir, V resuelve V = e_START + V·Q_A, el mismo sistema que las visitas de A. Ese sistema tiene solución única
si I − Q_A es invertible, y lo es: si A tuviera una clase cerrada S de estados transitorios alcanzable desde `START`,
cada tipo que visita un estado de S tendría todas sus filas en S dentro de S (A(i,·) es una media con pesos positivos
de las filas de los tipos que visitan i), y ese tipo no se absorbería nunca, en contra de que P_k es absorbente.
Esto da (a). Para (b), la conversión es el flujo hacia `CONV`:

  p(A) = Σ_i V(i) A(i, CONV) = Σ_i Σ_k w_k v_k(i) P_k(i, CONV) = Σ_k w_k p(P_k).  ∎

En lenguaje claro: el EMV de primer orden con recorridos mezclados reproduce exactamente cuántas veces se pasa por
cada estado y cuántas conversiones hay. Lo que **no** conserva es *qué tipo de cliente* hay detrás de cada visita.

## 2. θ_c(0) es el RE_null de cada tipo

**Lema 2.** θ_c(0, r) = 1 − Σ_k w_k p(P_k^{(c)}) / p̄, para cualquier núcleo r.

*Demostración.* Con ρ = 0 el núcleo no interviene: la masa que iba a c va a `NULL`. En P_k^{(c)} esa masa va a c y
desde c a `NULL` con probabilidad 1. Las dos cadenas coinciden en todas las demás transiciones, así que la
probabilidad de acabar en `CONV` desde `START` es la misma (c ≠ `START`). ∎

Es general: no depende de la familia de DGP del juguete. Responde a una de las preguntas abiertas del proyecto.

## 3. Resultado principal: dos cadenas agregadas con distintos pesos de visitas

Aplicamos el Lema 1 al **mundo sin c**, es decir, a la familia (P_k^{(c)}, w_k). Definimos

  P̃ = Agr(P^{(c)}, w),   P̃(i,·) = Σ_k w_k u_k(i) P_k(i,·) / Σ_k w_k u_k(i)   para i ≠ c,

y P̃(c,·) = `NULL` (las filas de c en P_k^{(c)} ya van a `NULL`). Es la cadena que estimaría un analista con los recorridos
**recortados en la primera visita a c**.

**Teorema 1.** Para todo canal c ≠ `START`:

  θ_c(0) = 1 − p(P̃) / p(P̄),
  RE_null(c; P̄) = 1 − p(P̄^{(c)}) / p(P̄),

y por tanto

  **sesgo_het(c) = RE_null(c; P̄) − θ_c(0) = [ p(P̃) − p(P̄^{(c)}) ] / p̄.**

Las dos cadenas P̃ y P̄^{(c)} tienen la misma forma: la fila de c va a `NULL` y, en cada estado i ≠ c, la fila es la
media de las filas de los tipos, ponderada por

- **P̃:** w_k u_k(i), las visitas a i que ocurren antes de c (las únicas que existen en el mundo sin c);
- **P̄^{(c)}:** w_k v_k(i), todas las visitas a i, también las que ocurren después de pasar por c.

*Demostración.* Por el Lema 2, θ_c(0) = 1 − Σ_k w_k p(P_k^{(c)})/p̄. Por el Lema 1 aplicado a (P^{(c)}, w),
Σ_k w_k p(P_k^{(c)}) = p(P̃). Por el Lema 1 aplicado a (P, w), p(P̄) = p̄. Para i ≠ c, P_k^{(c)}(i,·) = P_k(i,·), así que
P̃ y P̄^{(c)} solo se distinguen en los pesos. ∎

Precisión sobre el enunciado: θ_c(0) tiene la forma de un removal effect, con el **mismo denominador** p(P̄) = p̄ y con
P̃ en lugar de P̄^{(c)} en el numerador. No es "el RE de P̃" en sentido literal, porque P̃ ya es una cadena sin c.

En lenguaje claro: RE_null pregunta "¿cuánto convertiría la gente si c no existiera?" usando tasas de transición
calculadas con todas las visitas. Pero en el mundo sin c solo existen las visitas que ocurren antes de c. Si los
clientes que llegan a un estado *después* de pasar por c son de un tipo distinto de los que llegan *sin* pasar por c,
la tasa que usa RE_null está contaminada por gente que en el mundo sin c no estaría ahí.

## 4. Condición de anulación (suficiente)

Sean π_k(i) = w_k v_k(i)/V(i) y π̃_k(i) = w_k u_k(i)/U(i), con U(i) = Σ_k w_k u_k(i): la composición por tipos de las
visitas a i en total y en las visitas previas a c. Entonces

  P̄(i,·) − P̃(i,·) = Σ_k [π_k(i) − π̃_k(i)] P_k(i,·).

**Corolario 1 (condición suficiente).** Si para todo estado i ≠ c con U(i) > 0 se cumple

  Σ_k [π_k(i) − π̃_k(i)] P_k(i,·) = 0,                                         (C)

entonces P̃ = P̄^{(c)} en todos los estados alcanzables desde `START` y sesgo_het(c) = 0.
(C) se cumple en particular si en cada estado i ≠ c alcanzable sin pasar por c ocurre una de estas dos cosas:

- **(C1) filas homogéneas:** P_k(i,·) es igual para todos los tipos; o
- **(C2) misma composición:** π(i) = π̃(i), es decir, u_k(i)/v_k(i) no depende de k (la fracción de visitas a i que
  ocurren antes de c es la misma en todos los tipos).

*Demostración.* Si (C) vale en esos estados, las filas de P̃ y P̄^{(c)} coinciden en todos los estados alcanzables
desde `START` en P̃; por inducción sobre la distancia a `START`, el conjunto de estados alcanzables es el mismo en las
dos cadenas, y por tanto p(P̃) = p(P̄^{(c)}). Los estados con U(i) = 0 no se alcanzan en ninguna de las dos. ∎

**Caso particular (canal final).** Si desde c no se puede llegar a ningún otro estado transitorio en ningún tipo,
entonces u_k(i) = v_k(i) para todo i ≠ c y (C2) se cumple en todos ellos. Más en general basta que ningún estado
i ≠ c con U(i) > 0 sea alcanzable desde c.

**Por qué B da 0 en el juguete.** Desde B solo se va a `CONV` o `NULL` en los dos tipos: B es un canal final. Las
visitas a `START`, A y D ocurren todas antes de B, así que P̃ = P̄^{(B)}. La fila de B, que es donde los tipos
convierten muy distinto (0,7 frente a 0,15), no interviene, porque RE_null la manda a `NULL`. El sesgo no depende de
cómo convierten los tipos *en* c, sino de cómo convierten en los estados que hay *después* de c.

## 5. Fórmula exacta con K = 2 cuando los estados afectados van directamente a absorción

**Hipótesis (H).** En todo estado i ≠ c alcanzable sin pasar por c que **no** va directamente a absorción se cumple
(C). Sea J el conjunto de estados j ≠ c con U(j) > 0 que van directamente a absorción (P_k(j, ·) solo pone masa en
`CONV` y `NULL` para todo k). En el juguete, para c = A: `START` se visita una sola vez antes de todo (cumple C2), y
B y D van directamente a absorción, así que J = {B, D}.

Bajo (H), P̃ y P̄^{(c)} coinciden fuera de J. Como los estados de J no mandan masa a ningún transitorio, las visitas
esperadas a cada j ∈ J son las mismas en las dos cadenas, y valen U(j) (Lema 1 en el mundo sin c). Entonces

  p(P̃) − p(P̄^{(c)}) = Σ_{j∈J} U(j) [ P̃(j, CONV) − P̄(j, CONV) ].

Con K = 2, para cada j ∈ J escribimos

- b_k = P_k(j, `CONV`): tasa de conversión del tipo k en j;
- x_k = w_k u_k(j): visitas (ponderadas) del tipo k a j **antes** de pasar por c;
- y_k = w_k [v_k(j) − u_k(j)]: visitas del tipo k a j **después** de pasar por c;
- V_j = x_1 + x_2 + y_1 + y_2 = V(j).

Como P̃(j, CONV) = (x_1 b_1 + x_2 b_2)/U(j) y P̄(j, CONV) = Σ_k (x_k + y_k) b_k / V_j, la cuenta da

  U(j) [P̃(j, CONV) − P̄(j, CONV)] = [ (y_1 + y_2)(x_1 b_1 + x_2 b_2) − (x_1 + x_2)(y_1 b_1 + y_2 b_2) ] / V_j
                                    = (b_1 − b_2)(x_1 y_2 − x_2 y_1) / V_j.

**Teorema 2 (K = 2, estados terminales).** Bajo (H):

  **sesgo_het(c) = (1/p̄) · Σ_{j∈J} (b_{1j} − b_{2j}) (x_{1j} y_{2j} − x_{2j} y_{1j}) / V_j.**

Es exacta (no "proporcional a"), con p̄ = w_1 p(P_1) + w_2 p(P_2).

**Lectura del signo.** El término de j es positivo (RE_null exagera el efecto de c) cuando el tipo que mejor convierte
en j está sobrerrepresentado entre quienes llegan a j sin pasar por c: (b_1 − b_2) > 0 y x_1/x_2 > y_1/y_2.
Es negativo cuando el tipo que mejor convierte llega a j sobre todo a través de c.

**Corolario 2 (condición necesaria y suficiente "para cualquier tasa de conversión").** Fijados los recorridos hasta
J (es decir, x e y), sesgo_het(c) = 0 para **todos** los valores de las tasas b_{kj} si y solo si x_{1j} y_{2j} = x_{2j} y_{1j}
en cada j ∈ J con V_j > 0. (La fórmula es lineal en las diferencias b_{1j} − b_{2j}, que pueden variar por separado sin
cambiar x ni y.) Esta es la forma precisa en que (C2) es "necesaria": lo es si se exige que el sesgo sea 0 sea cual sea la
conversión en los estados terminales, no para unas tasas concretas.

**Comprobación a mano con el juguete (c = A).** p̄ = 0,3·0,676 + 0,7·0,0755 = 0,25565.

| j | b_1 − b_2 | x_1 | y_1 | x_2 | y_2 | V_j | término |
|---|---|---|---|---|---|---|---|
| B | 0,55 | 0,225 | 0,027 | 0,07 | 0,105 | 0,427 | 0,027996 |
| D | 0,65 | 0,03 | 0,0045 | 0,07 | 0,042 | 0,1465 | 0,004193 |

sesgo_het(A) = 0,032189 / 0,25565 = 0,1259, que coincide con 0,373 − 0,247 de la tabla de `teoria/definiciones.md` (redondeado).
Los clientes de intención alta llegan a B y a D sobre todo directamente, y los de intención baja sobre todo a través
de A. La cadena agregada mezcla las dos tasas; al quitar A aplica la tasa diluida a quienes llegan directos, subestima
la conversión sin A y exagera el mérito de A.

## 6. La condición suficiente no es necesaria: contraejemplo

Sesgos de signo contrario en dos estados terminales que se compensan. Canales A (= c), B, D; dos tipos con w = 0,5.

| | `START` → A, B, D, `NULL` | A → B, D, `CONV`, `NULL` | B → `CONV` | D → `CONV` |
|---|---|---|---|---|
| Tipo 1 | 0,2, 0,3, 0,3, 0,2 | 0,4, 0,4, 0,1, 0,1 | 0,6 | 0,2 |
| Tipo 2 | 0,6, 0,1, 0,1, 0,2 | 0,4, 0,4, 0,1, 0,1 | 0,2 | 0,6 |

Para B y para D: x_1 = 0,15, y_1 = 0,04, x_2 = 0,05, y_2 = 0,12, V = 0,36, así que x_1 y_2 − x_2 y_1 = 0,016 ≠ 0 y (C2)
falla; las filas de B y D difieren entre tipos, así que (C1) falla. Pero b_1 − b_2 = +0,4 en B y −0,4 en D:

  sesgo_het(A) = (0,4 · 0,016 − 0,4 · 0,016) / (0,36 · p̄) = 0.

La cadena agregada se equivoca en B (subestima) y en D (sobreestima) en la misma cantidad, y los errores se cancelan.
En lenguaje claro: un sesgo de heterogeneidad 0 en una cadena concreta **no** prueba que la cadena agregada sea
correcta. Se comprueba numéricamente en `tests/test_teoria.py`.

## 7. Sesgo de redirección cuando el núcleo apunta a un estado terminal

Sea h_k(c) = u_k(c) la probabilidad de que un cliente del tipo k llegue alguna vez a c, y g_k(r) la probabilidad de
convertir partiendo del estado r bajo P_k.

**Lema 3.** Si el núcleo redirige a un único estado r desde el que no se puede llegar a c (por ejemplo, un estado
terminal), entonces

  **sesgo_red(c, ρ) = θ_c(0) − θ_c(ρ) = ρ · Σ_k w_k h_k(c) g_k(r) / p̄.**

*Demostración.* En la cadena intervenida, un recorrido evita c con la misma probabilidad que en P_k, y en ese caso
convierte igual. Con probabilidad h_k(c) intenta entrar en c por primera vez; entonces va a r con probabilidad ρ y a
`NULL` con 1 − ρ. Desde r no se puede volver a intentar entrar en c, así que convierte con probabilidad g_k(r).
Por tanto p(P_k^{do,ρ}) = p(P_k^{(c)}) + ρ h_k(c) g_k(r), y basta restar el caso ρ = 0. ∎

En lenguaje claro: el sesgo de redirección es lineal en ρ y mide cuántas conversiones recupera el destino de la
redirección. Es grande para un canal muy transitado cuyos clientes convierten bien en el destino (un "peaje" de
clientes de intención alta), y pequeño para un canal cuyos clientes convierten poco en el destino.

**Consecuencia para comparar dos canales c y c′ con el mismo destino terminal r.** sesgo_red(c) > sesgo_red(c′) si y
solo si Σ_k w_k [h_k(c) − h_k(c′)] g_k(r) > 0, para todo ρ > 0.

## 8. Qué queda abierto

- Fórmula cerrada fuera de (H): cuando los estados afectados tienen transiciones entre canales (ciclos, retornos),
  la diferencia p(P̃) − p(P̄^{(c)}) deja de ser lineal en las filas. Se puede escribir con la identidad de la
  resolvente, p(A) − p(B) = e_START N_A (Q_A − Q_B) N_B r_B + e_START N_A (r_A − r_B), pero no da un signo sencillo.
- K > 2: el término de cada j terminal es Σ_{k<l} (b_k − b_l)(x_k y_l − x_l y_k)/V_j (misma cuenta), pendiente de
  escribir y comprobar.
- Sesgo de redirección con núcleos que permiten volver a c (r no terminal): p(P_k^{do,ρ}) deja de ser lineal en ρ.
