# 💰 Gerenciador de Finanças Pessoais

Um aplicativo web simples, intuitivo e moderno para gerenciamento de finanças pessoais. O sistema permite registrar movimentações diárias (entradas e saídas), visualizar gráficos consolidados do ano e acompanhar o histórico de relatórios mensais de forma prática.

---

## 🛠️ Tecnologias Utilizadas

- **Backend:** Python 3, Django
- **Frontend:** HTML5, CSS3, JavaScript
- **Estilização & UI:** Bootstrap 5 (ou Tailwind CSS)
- **Gráficos:** Chart.js (via CDN)
- **Banco de Dados:** SQLite (Padrão do Django)

---

## ✨ Funcionalidades Principais

- **Gestão de Transações:** Cadastro de movimentações financeiras com nome, valor, data e tipo (Entrada/Lucro ou Saída/Gasto).
- **Painel Geral (Mês Atual):**
  - Cards informativos com Saldo Geral Acumulado, Entradas do Mês, Gastos do Mês e Saldo Líquido.
  - Barra de pesquisa inteligente (busca simultânea por **nome** ou **valor**).
  - Filtros rápidos por tipo (Entradas/Gastos) e ordenação por valor ou data.
- **Histórico & Análise Anual:**
  - Seletor de ano com histórico dinâmico.
  - **Gráfico de Barras Comparativo:** Exibição lado a lado das Entradas (Verde) e Saídas (Vermelha) para cada um dos 12 meses do ano, com tooltip ao passar o cursor sobre as barras.
  - Consulta aos lançamentos e relatórios detalhados de meses anteriores.

---

## 🚀 Como Executar o Projeto Localmente

### Pré-requisitos
- Python 3.10+ instalado
- Git instalado

### Passo a Passo

1. **Clone o repositório:**
   ```bash
   git clone [https://github.com/seu-usuario/seu-repositorio.git](https://github.com/seu-usuario/seu-repositorio.git)
   cd seu-repositorio