# 03 — Template do Relatório de Auditoria (Fase 2)

Use **exatamente** esta estrutura. Substitua os `<placeholders>`. Findings ordenados **CRITICAL → HIGH → MEDIUM → LOW**; dentro de cada severidade, ordene por impacto. Numere os findings sequencialmente (F-01, F-02, ...).

````markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta>
Stack:   <linguagem> + <framework>
Files:   <N> analyzed | ~<L> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>
Deprecated APIs: <n encontradas | none found>

## Findings

### [CRITICAL] F-01 — <Nome do anti-pattern> (AP-xx)
File: <caminho/arquivo.ext>:<linha> ou :<inicio>-<fim>   (liste mais de um local separado por vírgula)
Description: <o que está no código, concreto, citando o trecho/símbolo>
Impact: <consequência real>
Recommendation: <ação concreta> (Playbook PB-xx)

### [HIGH] F-02 — ...
...

### [MEDIUM] F-xx — ...
...

### [LOW] F-xx — ...
...

================================
Total: <N> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
````

## Regras

1. **Arquivo e linha exatos**: verifique cada referência abrindo o arquivo com números de linha. Intervalos para blocos (`models.py:133-169`), linhas pontuais separadas por vírgula para ocorrências repetidas.
2. **Uma entrada por problema**, mesmo que ocorra em vários lugares (liste os locais).
3. **Description** descreve o fato; **Impact** o risco; **Recommendation** o conserto concreto com referência ao playbook.
4. **Segredos**: nunca copie o valor integral de uma credencial; descreva (`SECRET_KEY hardcoded`) e aponte a linha.
5. **Summary** deve bater com a contagem real de findings.
6. APIs deprecated entram como findings normais (com `(AP-xx / Deprecated)` no título) e são contadas na linha `Deprecated APIs`.
7. Finalize **sempre** com a pergunta de confirmação e pare.
8. Se o projeto já possui boa separação em algum aspecto, não invente finding — reporte só o que for verificável.
