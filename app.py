import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Configuração da página para mobile-friendly
st.set_page_config(page_title="Finanças & Investimentos", layout="wide")

ARQUIVO_DADOS = "dados_financeiros_completos.csv"
ARQUIVO_CONFIG = "config_perfil.csv"

# --- FUNÇÕES DE PERSISTÊNCIA ---
def carregar_dados():
    if os.path.exists(ARQUIVO_DADOS):
        return pd.read_csv(ARQUIVO_DADOS).to_dict('records')
    return []

def carregar_config():
    if os.path.exists(ARQUIVO_CONFIG):
        return pd.read_csv(ARQUIVO_CONFIG).iloc[0].to_dict()
    return {"salario": 5000.0, "meta": 500.0}

def salvar_tudo(gastos, salario, meta):
    pd.DataFrame(gastos).to_csv(ARQUIVO_DADOS, index=False)
    pd.DataFrame([{"salario": salario, "meta": meta}]).to_csv(ARQUIVO_CONFIG, index=False)

# --- INICIALIZAÇÃO ---
config = carregar_config()
if 'gastos' not in st.session_state:
    st.session_state.gastos = carregar_dados()

st.title("💰 Finanças, Metas & Investimentos")

# --- SIDEBAR (CONFIGURAÇÕES E METAS) ---
with st.sidebar:
    st.header("⚙️ Configurações")
    salario = st.number_input("Salário Líquido (R$)", min_value=0.0, value=float(config['salario']), step=100.0)
    meta_poupanca = st.number_input("Meta de Economia (R$)", min_value=0.0, value=float(config['meta']), step=50.0)
    
    if st.button("💾 Salvar Configurações"):
        salvar_tudo(st.session_state.gastos, salario, meta_poupanca)
        st.success("Configurações salvas!")

st.divider()

# --- ÁREA DE ENTRADA (CREATE) ---
c1, c2, c3 = st.columns([2, 1, 1])
with c1:
    nome = st.text_input("Descrição do Gasto ou Investimento", placeholder="Ex: Aluguel ou Tesouro Direto")
with c2:
    valor = st.number_input("Valor (R$)", min_value=0.0, step=10.0)
with c3:
    tipo = st.selectbox("Tipo", ["Gasto", "Investimento"])

cat_opcoes = ["Moradia", "Alimentação", "Transporte", "Lazer", "Saúde", "Educação", "Investimento", "Outros"]
categoria = st.selectbox("Categoria", cat_opcoes)

if st.button("➕ Adicionar Registro", use_container_width=True):
    if nome and valor > 0:
        st.session_state.gastos.append({"Nome": nome, "Valor": valor, "Categoria": categoria, "Tipo": tipo})
        salvar_tudo(st.session_state.gastos, salario, meta_poupanca)
        st.rerun()

st.divider()

# --- CÁLCULOS E BARRA DE PROGRESSO ---
if st.session_state.gastos:
    df = pd.DataFrame(st.session_state.gastos)
    total_gastos = df[df["Tipo"] == "Gasto"]["Valor"].sum()
    total_investido = df[df["Tipo"] == "Investimento"]["Valor"].sum()
    
    saldo_apos_gastos = salario - total_gastos
    saldo_final_livre = salario - total_gastos - meta_poupanca
    
    # Barra de Progresso de Gastos
    st.write(f"### 📊 Uso da Renda (R$ {total_gastos:,.2f} de R$ {salario:,.2f})")
    progresso_percent = min(total_gastos / salario, 1.0) if salario > 0 else 0
    cor_barra = "green" if progresso_percent < 0.7 else "orange" if progresso_percent < 0.9 else "red"
    st.progress(progresso_percent)
    st.caption(f"Você já utilizou {progresso_percent*100:.1f}% do seu salário com despesas.")

    # Métricas Principais
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Investido", f"R$ {total_investido:,.2f}")
    m2.metric("Meta de Poupança", f"R$ {meta_poupanca:,.2f}")
    m3.metric("Saldo Livre Real", f"R$ {saldo_final_livre:,.2f}", 
              delta=f"{((total_investido/meta_poupanca)*100 if meta_poupanca > 0 else 0):.1f}% da meta atingida")

    # --- CRUD: TABELA PARA EDITAR/DELETAR ---
    st.write("### 📝 Gerenciar Lançamentos")
    idx_remover = -1
    
    for i, linha in enumerate(st.session_state.gastos):
        cols = st.columns([2, 1, 1, 1, 0.4, 0.4])
        with cols[0]:
            n = st.text_input(f"n{i}", linha["Nome"], key=f"n_{i}", label_visibility="collapsed")
        with cols[1]:
            v = st.number_input(f"v{i}", value=float(linha["Valor"]), key=f"v_{i}", label_visibility="collapsed")
        with cols[2]:
            t = st.selectbox(f"t{i}", ["Gasto", "Investimento"], index=0 if linha["Tipo"]=="Gasto" else 1, key=f"t_{i}", label_visibility="collapsed")
        with cols[3]:
            c = st.selectbox(f"c{i}", cat_opcoes, index=cat_opcoes.index(linha["Categoria"]), key=f"c_{i}", label_visibility="collapsed")
        
        # Atualiza em tempo real
        st.session_state.gastos[i] = {"Nome": n, "Valor": v, "Categoria": c, "Tipo": t}
        
        with cols[4]:
            if st.button("💾", key=f"s_{i}"):
                salvar_tudo(st.session_state.gastos, salario, meta_poupanca)
                st.toast("Salvo!")
        with cols[5]:
            if st.button("🗑️", key=f"d_{i}"):
                idx_remover = i

    if idx_remover != -1:
        st.session_state.gastos.pop(idx_remover)
        salvar_tudo(st.session_state.gastos, salario, meta_poupanca)
        st.rerun()

    # Gráficos
    st.divider()
    g1, g2 = st.columns(2)
    with g1:
        fig_cat = px.pie(df, values='Valor', names='Categoria', title="Gastos por Categoria", hole=.3)
        st.plotly_chart(fig_cat, use_container_width=True)
    with g2:
        fig_tipo = px.bar(df.groupby("Tipo")["Valor"].sum().reset_index(), x="Tipo", y="Valor", color="Tipo", title="Gastos vs Investimentos")
        st.plotly_chart(fig_tipo, use_container_width=True)

else:
    st.info("Aguardando seu primeiro lançamento para gerar o painel...")
