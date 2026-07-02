# KNHANES 2008–2011 — manifesto de ficheiros (janela DXA)

Fonte: KDCA, portal KNHANES → 원시자료 → Download
(`https://knhanes.kdca.go.kr/knhanes/rawDataDwnld/rawDataDwnld.do`).
Confirmado via API `findRawdtaList.json` (filtro bizBgngYr=2008, bizEndYr=2011) em 2026-06-25.

A janela de DXA do KNHANES é exactamente 2008–2011 (equipamento Hologic Discovery),
conforme nota oficial: *"Bone density and body fat test (DXA) applies only from 2008 to 2011"*.
Sítios DXA: coluna lombar, colo do fémur, anca total (total hip ↔ total femur do artigo original).

## Ficheiros descarregados (formato SAS) — 2026-06-25

Por cada ano, dois ficheiros. O Basic DB vem em ZIP (contém o .sas7bdat);
o DXA vem como .sas7bdat directo.

| Ano | Base clínica (기본 DB) | DXA (골밀도 및 체지방검사) |
|-----|----------------------|---------------------------|
| 2008 | `HN08_ALL(SAS).zip` | `hn08_dxa.sas7bdat` |
| 2009 | `HN09_ALL(SAS).zip` | `hn09_dxa.sas7bdat` |
| 2010 | `HN10_ALL(SAS).zip` | `hn10_dxa.sas7bdat` |
| 2011 | `HN11_ALL(SAS).zip` | `hn11_dxa.sas7bdat` |

Mecanismo de download (replicável): POST `/knhanes/api/file/download.json`
`{type:'RD', dtlSn:<sasRawdtaSeq>, flSn:<sasAtchFileNo>, eml:<email>}` → devolve
`downUrl` (ficheiro real em is.kdca.go.kr) + `orgNm`. Requer sessão com login.

Nota: o "Basic DB" (기본 DB) agrega questionário de saúde + exame (검진조사) + nutrição.
As variáveis BMD/T-score podem estar dentro do Basic DB e/ou no ficheiro DXA dedicado —
confirmar pelo codebook qual contém os T-scores dos três sítios. Descarregar ambos por segurança.

Outros ficheiros de exame existentes nestes anos (NÃO necessários): `HNYR_OE` (oral),
`HNYR_EYE` (oftalmológico), `HNYR_ENT` (otorrino).

## Codebooks / guias
Menu raw data → Data Analysis Guidelines (이용지침서 / Variable description), por ciclo:
KNHANES IV (2007–2009) e KNHANES V (2010–2012). Essenciais para o crosswalk.

## Notas técnicas
- Login obrigatório no portal para descarregar.
- O filtro por ano da página não re-renderiza de forma fiável a lista no ecrã (bug de
  front-end); a API devolve os dados correctos. Se a lista não actualizar, recarregar a página.
- Leitura em Python: `pyreadstat.read_sas7bdat()` (SAS) ou `read_sav()` (SPSS).
