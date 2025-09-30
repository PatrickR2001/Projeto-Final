## **Projeto Final — Teste A/B + SQL**

### **Este projeto reúne duas entregas:**

- Teste A/B de um recomendador em uma loja online (funil product_page → product_cart → purchase).

- Consultas SQL sobre um catálogo de livros (livros, autores, editoras, ratings e reviews).

- Os notebooks executam a análise e os resultados principais estão exportados em Output/ (imagens) e no PDF de apresentação.

---

.
├─ Notebook Teste A_B/
│  ├─ raw/                             # CSVs do experimento A/B
│  └─ Teste A-B.ipynb                  # EDA + funil + z-tests
├─ Notebook SQL/
│  ├─ external/
│  │  └─ CA.pem                        # (opcional) certificado para conexões SSL
│  └─ Projeto SQL.ipynb                # consultas SQL + resultados
├─ Output/
│  ├─ Distribuição de número de eventos por usuário.png
│  ├─ Eventos por dia (A vs B) — somente campanhas no período.png
│  ├─ Funil de Conversão (14 dias) - Comparação Grupo A vs Grupo B.png
│  ├─ Funil de Conversão(todos os usuários).png
│  ├─ Número de eventos por dia (A vs B).png
│  ├─ Taxa de Conversão (14 dias) - Grupo A vs Grupo B.png
│  └─ Projeto Final TripleTen.pdf      # apresentação final
├─ requirements.txt
└─ README.md

---

# **Como reproduzir**

## **Crie o ambiente e instale dependências**

**(Windows)**
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

**(macOS/Linux)**
 python -m venv .venv
source .venv/bin/activate
 pip install -r requirements.txt

 ---

 # **Dados do Teste A/B**
**Coloque estes arquivos originais em Notebook Teste A_B/raw/:**

- ab_project_marketing_events_us.csv

- final_ab_new_users_upd_us.csv

- final_ab_events_upd_us.csv

- final_ab_participants_upd_us.csv

**Execute os notebooks**

- Notebook Teste A_B/Teste A-B.ipynb

- Notebook SQL/Projeto SQL.ipynb

*As figuras principais são salvas em Output/ (já há versões prontas)*

---

# **Parte 1 — Teste A/B (resumo)**

**Escopo**

- Teste recommender_system_test (UE, novos usuários).

- Captação: 07–21/12/2020 | Janela: 14 dias após cadastro.

- Eventos do funil: product_page, product_cart, purchase.

**Limpezas/validações**

- Remoção de 441 usuários presentes em A e B (sobreposição).

- Filtros por região/tempo + normalização de tipos de dados.

**Volumetria (14 dias)**

- Participantes: A=2.279, B=761

- product_page: A=1.476 | B=431

- product_cart: A=686 | B=214

- purchase: A=734 | B=221

**Taxas (sobre participantes)**

- product_page: A 64,8% vs B 56,6%

- product_cart: A 30,1% vs B 28,1%

- purchase: A 32,2% vs B 29,0%

**Z-tests (α=0,05)**

- product_page: significativo (z≈4,02; p<0,001) — A > B

- product_cart: não significativo (z≈1,04; p≈0,30)

- purchase: não significativo (z≈1,63; p≈0,10)

**Conclusão do A/B**

- Houve melhora apenas no topo do funil (visita à página de produto).

- Cart e purchase não apresentaram ganho estatístico.

- Decisão: não recomendar rollout ainda; priorizar iterações no recomendador/UX focadas em meio/fim do funil + rodar novo A/B com poder amostral e bloqueios de sazonalidade.

---

# **Parte 2 — SQL (resumo)**

**Base:** PostgreSQL com tabelas `books`, `authors`, `publishers`, `ratings`, `reviews`.

**Principais respostas**

1. Livros após 01/01/2000: 819 títulos.

2. Engajamento por livro: tabela com `n_reviews`, `n_ratings`, `avg_rating`.

3. Editora com mais livros (>50 páginas): Penguin Books (42); depois Vintage (31); Grand Central Publishing (25); Penguin Classics (24); Ballantine Books (19).

4. Autor com maior média (≥50 ratings por livro): J.K. Rowling/Mary GrandPré (4,284); seguidos de Markus Zusak/Cao Xuân Việt Khương (4,264); J.R.R. Tolkien (4,258); Louisa May Alcott (4,192); Rick Riordan (4,081).

5. Heavy raters (>50 avaliações): 6 usuários; média de 24,33 reviews por usuário.

**Insights**

- Catálogo pós-2000 robusto → base para campanhas temáticas.

- Editoras líderes em títulos “completos” → potenciais parcerias/coleções.

- Autores com nota alta e base sólida → curadoria premium.

- Heavy raters → embaixadores para reviews e testes beta.

---

# **Saídas (Output)**

- PNGs com os principais gráficos: funis, taxas, distribuição e série temporal.

- PDF Projeto Final TripleTen.pdf com uma apresentação executiva (13 slides).

---

# **Limitações & próximos passos**

- A/B sem ganho no fim do funil → novo ciclo de experimento (hipóteses mais direcionadas, power adequado e mitigação de sazonalidade).

- Investigar segmentações (dispositivo, coorte, categoria) e impactos do período (dezembro/feriados).

- Aplicar insights SQL em curadorias e recomendações contextuais (PDP: prova social, frete/prazo, ranking).

---

Ver versões em requirements.txt. Principais pacotes:
`pandas`, `numpy`, `matplotlib`, `seaborn`, `scipy`, `sqlalchemy`, `psycopg2-binary`, Jupyter/VSCode.