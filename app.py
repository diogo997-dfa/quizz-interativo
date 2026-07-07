import streamlit as st
import sqlite3
import pandas as pd

# --- 1. CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Quiz Educativo Pro", layout="centered")

# --- 2. BANCO DE DADOS (Inicialização) ---
def inicializar_bd():
    conn = sqlite3.connect('escola.db')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS utilizadores (id INTEGER PRIMARY KEY, user TEXT, pass TEXT)')
    cursor.execute('CREATE TABLE IF NOT EXISTS resultados (id INTEGER PRIMARY KEY, user TEXT, pontuacao INTEGER)')
    conn.commit()
    conn.close()

inicializar_bd()

# --- QUESTÕES ---
questoes = [
    {"pergunta": "O que é o Hardware?", "opcoes": ["A parte física", "Programas", "Dados", "Redes"], "correta": "A parte física", "img": "https://picsum.photos/id/1/400/300"},
    {"pergunta": "Qual destes é um Software?", "opcoes": ["Monitor", "Teclado", "Windows", "Rato"], "correta": "Windows", "img": "https://picsum.photos/id/2/400/300"},
    {"pergunta": "O que é a CPU?", "opcoes": ["Memória", "Processador", "Disco", "Fonte"], "correta": "Processador", "img": "https://picsum.photos/id/3/400/300"},
    {"pergunta": "O que faz a memória RAM?", "opcoes": ["Armazena ficheiros", "Armazena temporariamente", "Conecta rede", "Calcula vídeo"], "correta": "Armazena temporariamente", "img": "https://picsum.photos/id/4/400/300"},
    {"pergunta": "Qual o periférico de entrada?", "opcoes": ["Monitor", "Impressora", "Teclado", "Colunas"], "correta": "Teclado", "img": "https://picsum.photos/id/5/400/300"},
    {"pergunta": "O que é um Sistema Operativo?", "opcoes": ["Um Software", "Um Hardware", "Um periférico", "Um cabo"], "correta": "Um Software", "img": "https://picsum.photos/id/6/400/300"},
    {"pergunta": "O que significa 'Input'?", "opcoes": ["Saída", "Entrada", "Processamento", "Armazenamento"], "correta": "Entrada", "img": "https://picsum.photos/id/7/400/300"},
    {"pergunta": "O que faz um Disco Rígido?", "opcoes": ["Processa dados", "Armazena permanentemente", "Exibe imagem", "Som"], "correta": "Armazena permanentemente", "img": "https://picsum.photos/id/8/400/300"},
    {"pergunta": "O que é Wi-Fi?", "opcoes": ["Cabo", "Rede sem fios", "Processador", "Software"], "correta": "Rede sem fios", "img": "https://picsum.photos/id/9/400/300"},
    {"pergunta": "Qual componente exibe a imagem?", "opcoes": ["Fonte", "Monitor", "Teclado", "Motherboard"], "correta": "Monitor", "img": "https://picsum.photos/id/10/400/300"}
]

# --- 4. GESTÃO DE ESTADO ---
if 'pagina' not in st.session_state: st.session_state.pagina = 'bem-vindo'
if 'idx' not in st.session_state: st.session_state.idx = 0
if 'score' not in st.session_state: st.session_state.score = 0
if 'feedback' not in st.session_state: st.session_state.feedback = None
if 'usuario_atual' not in st.session_state: st.session_state.usuario_atual = None
if 'admin_logado' not in st.session_state: st.session_state.admin_logado = False
if 'efeito' not in st.session_state: st.session_state.efeito = None

# --- 5. NAVEGAÇÃO E ECRÃS ---

if st.session_state.pagina == 'bem-vindo':
    st.title("🌟 Bem-vindo ao Portal do Saber!")
    st.image("https://images.unsplash.com/photo-1523240795612-9a054b0db644?q=80&w=800")
    if st.button("👉 Clique aqui para fazer o Login (Aluno)"):
        st.session_state.pagina = 'login'
        st.rerun()
    if st.sidebar.button("⚙️ Painel do Professor"):
        st.session_state.pagina = 'admin'
        st.rerun()

elif st.session_state.pagina == 'login':
    st.title("🔐 Login de Aluno")
    nome = st.text_input("Nome")
    pw = st.text_input("Palavra-passe", type="password")
    if st.button("Entrar"):
        conn = sqlite3.connect('escola.db')
        user = conn.execute("SELECT * FROM utilizadores WHERE user=? AND pass=?", (nome, pw)).fetchone()
        conn.close()
        if user:
            st.session_state.usuario_atual = nome
            st.session_state.pagina = 'quiz'
            st.rerun()
        else:
            st.error("Dados incorretos!")
    if st.button("⬅️ Voltar"): st.session_state.pagina = 'bem-vindo'; st.rerun()

elif st.session_state.pagina == 'admin':
    st.title("👨‍🏫 Painel de Administração")
    if not st.session_state.admin_logado:
        senha = st.text_input("Código de Acesso Admin", type="password")
        if senha == "admin123": st.session_state.admin_logado = True; st.rerun()
    else:
        col_conteudo, col_imagem = st.columns([1, 1])
        with col_conteudo:
            tab1, tab2 = st.tabs(["📊 Relatório", "⚙️ Gestão"])
            with tab1:
                st.subheader("Relatório de Progresso")
                if st.button("🔄 Atualizar"): st.rerun()
                conn = sqlite3.connect('escola.db')
                df = pd.read_sql_query("SELECT * FROM resultados", conn)
                st.table(df)
                conn.close()
            with tab2:
                st.subheader("Adicionar Aluno")
                with st.form("form_novo_aluno"):
                    n = st.text_input("Nome"); p = st.text_input("Pass", type="password")
                    if st.form_submit_button("Adicionar"):
                        conn = sqlite3.connect('escola.db')
                        conn.execute("INSERT INTO utilizadores (user, pass) VALUES (?, ?)", (n, p))
                        conn.commit(); conn.close(); st.success("Adicionado!")
        with col_imagem:
            st.markdown('<div style="text-align: center; padding-top: 50px;"><h1 style="font-size: 150px;">👨‍🏫</h1></div>', unsafe_allow_html=True)
            if st.button("🚪 Sair do Painel"): st.session_state.admin_logado = False; st.rerun()
    st.divider()
    if st.button("⬅️ Voltar ao Início"): st.session_state.pagina = 'bem-vindo'; st.rerun()

elif st.session_state.pagina == 'quiz':
    # --- BARRA LATERAL PARA SAÍDA ---
    with st.sidebar:
        st.write(f"👤 Aluno: {st.session_state.usuario_atual}")
        if st.button("💾 Guardar e Sair"):
            conn = sqlite3.connect('escola.db')
            conn.execute('INSERT INTO resultados (user, pontuacao) VALUES (?, ?)', 
                         (st.session_state.usuario_atual, st.session_state.score))
            conn.commit()
            conn.close()
            st.session_state.score = 0
            st.session_state.idx = 0
            st.session_state.pagina = 'bem-vindo'
            st.rerun()

    # --- CORPO DO QUIZ ---
    q = questoes[st.session_state.idx]
    st.subheader(f"Questão {st.session_state.idx + 1} de 10")
    st.image(q["img"])
    
    # Se já houve feedback, não permitimos mudar a opção para evitar erros de lógica
    if not st.session_state.feedback:
        escolha = st.radio(q["pergunta"], q["opcoes"], key="radio_quiz")
        if st.button("Submeter Resposta"):
            if escolha == q["correta"]:
                st.session_state.score += 1
                st.session_state.feedback = ("success", "Correto!")
            else:
                st.session_state.feedback = ("error", f"Ops! A correta era: {q['correta']}.")
            st.rerun()
    
    # Exibir feedback e botão avançar
    if st.session_state.feedback:
        t, m = st.session_state.feedback
        if t == "success": 
            st.success(m)
            st.balloons()
        else: 
            st.error(m)
            st.snow()
            
        if st.button("➡️ Avançar"):
            st.session_state.feedback = None
            if st.session_state.idx < 9: 
                st.session_state.idx += 1
                st.rerun()
            else: 
                st.session_state.pagina = 'resultado'
                st.rerun()
elif st.session_state.pagina == 'resultado':
    st.title("Quiz Finalizado! 🎉")
    st.subheader(f"A tua pontuação: {st.session_state.score}/10")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("💾 Guardar e Terminar"):
            conn = sqlite3.connect('escola.db')
            conn.execute('INSERT INTO resultados (user, pontuacao) VALUES (?, ?)', (st.session_state.usuario_atual, st.session_state.score))
            conn.commit(); conn.close()
            st.session_state.update({'score': 0, 'idx': 0, 'pagina': 'bem-vindo'})
            st.rerun()
    with col2:
        if st.button("🔄 Reiniciar Quiz"):
            st.session_state.update({'score': 0, 'idx': 0, 'pagina': 'quiz'})
            st.rerun()