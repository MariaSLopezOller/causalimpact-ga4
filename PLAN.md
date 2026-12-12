# Proyecto: ¿Cuánto nos podemos fiar de una medición de incrementalidad? (CausalImpact + synthetic control)


## Pregunta
Si apagas o lanzas una campaña en un país, ¿cuánto efecto mide CausalImpact, y cuánto se equivoca cuando no hay efecto?

## Datos
Dataset público de GA4 en BigQuery (`bigquery-public-data.ga4_obfuscated_sample_ecommerce`, nov-2020 a ene-2021): sesiones y compras diarias por país (SQL del curso de Simmer, proyecto C:/Users/maria/sql-ga4).

## Pasos
1. SQL en BigQuery: serie diaria por país (sesiones, compras, ingresos).
2. Inyectar un efecto conocido (+10 % desde una fecha) en un país "tratado" y comprobar si CausalImpact lo recupera (y con qué intervalo).
3. Placebos: repetir en países sin efecto → cuántas veces "encuentra" un efecto que no existe (falsos positivos).
4. Synthetic control con los mismos datos y comparación de resultados.
5. Qué comprobar antes de creerse un resultado: lista corta (supuestos, series de control, periodo previo, estacionalidad, Black Friday).

## Herramientas
Python con una librería ligera (`causalimpact` sobre statsmodels; evitar TensorFlow por memoria) o R con la CausalImpact original de Google. BigQuery para los datos.

## Entregables
- Página del portfolio en inglés y en castellano (/es/).
- Entrada del blog + post de LinkedIn (editor-blog): enlaza con "From Trusted Data to Useful AI": confianza en la medición.
- Frase para entrevistas: dónde lo usaría (geo-holdouts de paid search, apagado de canales).
