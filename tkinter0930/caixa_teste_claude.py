"""
CAIXA ELETRÔNICO com tela de login (Tkinter)
Junção de: tela de teste2.py (login) + caixa_eletronico.py (caixa)

COMO EXECUTAR
    1. Salve este arquivo na pasta logica/tkinter0930.
    2. A imagem deve estar em logica/tkinter0731/Profile.png.
    3. No VS Code, abra o terminal (Terminal > New Terminal).
    4. Confira o Python:      python --version
    5. Na pasta logica, rode: python tkinter0930/caixa_login.py
       (ou clique no botão "Run Python File")
    Não é necessário instalar nada com pip.

SE DER ERRO
    - "python" não reconhecido: use py (Windows) ou python3 (Mac/Linux).
    - "No module named tkinter": teste com python -m tkinter.
    - Imagem não encontrada: veja no terminal os caminhos procurados.

ATENÇÃO
    O programa lê e altera o contas.json que está na mesma pasta dele.

COMO LER ESTE CÓDIGO
    - Blocos entre aspas triplas explicam uma seção ou função.
    - Linhas com # explicam o trecho logo abaixo.
    - "O QUÊ" = o que faz | "COMO" = como faz | "POR QUÊ" = motivo da escolha

MAPA
    1. Importações
    2. Configurações
    3. Arquivo e senha
    4. Regra das cédulas
    5. Ações (o que acontece em cada botão)
    6. Interface (montagem da janela)
"""

# =============================================================
# 1. IMPORTAÇÕES
# =============================================================
"""
Importar é trazer ferramentas prontas do Python.
Assim não precisamos escrevê-las do zero.
"""

# hashlib: transforma a senha em um código. POR QUÊ: não gravar a senha legível.
import hashlib
# json: converte dicionários em texto e vice-versa. POR QUÊ: salvar as contas.
import json
# os: conversa com o sistema (caminhos, arquivos, números aleatórios).
import os
# tkinter: cria janelas e botões. "as tk" é um apelido para escrever menos.
import tkinter as tk
# messagebox: janelinhas de aviso, erro e pergunta.
from tkinter import messagebox


# =============================================================
# 2. CONFIGURAÇÕES
# =============================================================
"""
Valores que você pode querer mudar ficam juntos aqui.
POR QUÊ: para ajustar o programa sem procurar no meio do código.
"""

# COMO: __file__ é este arquivo; abspath dá o caminho completo;
# dirname fica só com a pasta.
# POR QUÊ: o arquivo de contas fica sempre ao lado do programa.
PASTA = os.path.dirname(os.path.abspath(__file__))

# join une pasta e nome usando a barra certa de cada sistema.
ARQUIVO_CONTAS = os.path.join(PASTA, "contas.json")

# Dinheiro que uma conta nova recebe.
SALDO_INICIAL = 1000

# Lista de valores que o caixa recusa. É lista para aceitar vários.
SAQUES_PROIBIDOS = [11]

# Cor no formato #RRGGBB (vermelho, verde, azul).
# Bege, a mesma cor da tela de teste2.
COR_FUNDO = "#F5F5DC"

# Locais onde a imagem pode estar, em relação a este programa:
#   1) na mesma pasta (programa salvo dentro de tkinter0731)
#   2) na subpasta tkinter0731 (programa salvo um nível acima)
#   3) na pasta vizinha tkinter0731 (programa salvo, por exemplo,
#      em tkinter0930). ".." significa "voltar uma pasta".
# POR QUÊ: caminho relativo funciona em qualquer computador,
# diferente de um caminho fixo como C:\\Users\\...
CAMINHOS_IMAGEM = [
    os.path.join(PASTA, "Profile.png"),
    os.path.join(PASTA, "tkinter0731", "Profile.png"),
    os.path.join(PASTA, "..", "tkinter0731", "Profile.png"),
]

# Largura e altura máximas da imagem na tela, em pixels.
TAMANHO_IMAGEM = 230

# Guarda quem está logado. Texto vazio significa "ninguém".
# POR QUÊ: saque, depósito e saldo precisam saber de qual conta se trata.
usuario_atual = ""


# =============================================================
# 3. ARQUIVO E SENHA
# =============================================================
def carregar_contas():
    """
    O QUÊ:   lê todas as contas salvas.
    COMO:    abre o arquivo JSON e o converte em dicionário.
    POR QUÊ: os dados precisam continuar existindo após fechar o programa.
    FORMATO: {"ana": {"sal": "...", "senha": "...", "saldo": 1000}}
    """
    # Na primeira execução o arquivo ainda não existe.
    # Devolver {} (dicionário vazio) evita um erro.
    if not os.path.exists(ARQUIVO_CONTAS):
        return {}

    # "r" = ler. utf-8 preserva os acentos.
    # "with" fecha o arquivo sozinho, mesmo se ocorrer erro.
    with open(ARQUIVO_CONTAS, "r", encoding="utf-8") as arquivo:
        # load lê o texto do arquivo e devolve um dicionário.
        return json.load(arquivo)


def salvar_contas(contas):
    """
    O QUÊ:   grava todas as contas no arquivo.
    COMO:    escreve em um arquivo temporário e depois troca pelo original.
    POR QUÊ: se a gravação falhar no meio, o original continua inteiro.
    RECEBE:  contas, o dicionário completo.
    """
    # Ex.: contas.json vira contas.json.tmp
    temporario = ARQUIVO_CONTAS + ".tmp"

    # "w" = escrever do zero (seguro aqui, pois é o temporário).
    with open(temporario, "w", encoding="utf-8") as arquivo:
        # indent=4 deixa o arquivo organizado para leitura humana.
        # ensure_ascii=False mantém os acentos legíveis.
        json.dump(contas, arquivo, indent=4, ensure_ascii=False)

    # Só chega aqui se a escrita deu certo: substitui o original.
    os.replace(temporario, ARQUIVO_CONTAS)


def embaralhar_senha(senha, sal):
    """
    O QUÊ:   transforma a senha em um código.
    COMO:    mistura senha + sal usando SHA-256 muitas vezes (PBKDF2).
    POR QUÊ: quem abrir o arquivo não lê a senha diretamente.
    DEVOLVE: texto com letras e números.
    """
    # encode() converte texto em bytes, formato exigido pela função.
    # 100_000 = número de repetições; dificulta tentativas de adivinhação.
    # O _ no número serve só para facilitar a leitura.
    codigo = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal.encode(), 100_000)

    # hex() converte os bytes em texto, que o JSON consegue guardar.
    return codigo.hex()


# =============================================================
# 4. REGRA DAS CÉDULAS
# =============================================================
def separar_cedulas(valor):
    """
    O QUÊ:   decide quais notas entregar.
    COMO:    trata o valor ímpar com uma nota de 5 e divide o resto
             da maior nota para a menor.
    POR QUÊ: assim entrega poucas notas e não "sobra" valor sem troco.
    RECEBE:  valor inteiro maior que zero.
    DEVOLVE: {nota: quantidade}, ou None se for impossível pagar.
    """
    # Dicionário que vai acumular o resultado.
    cedulas = {}

    # resto = quanto ainda falta pagar.
    resto = valor

    # % dá o resto da divisão. Se resto % 2 não é 0, o valor é ímpar.
    # POR QUÊ: as outras notas são pares; só a de 5 torna a soma ímpar.
    if resto % 2 != 0:
        # 1 e 3 são menores que 5: não há como pagar.
        if resto < 5:
            return None
        # Reserva uma nota de 5 e desconta do que falta.
        cedulas[5] = 1
        resto = resto - 5

    # Agora resto é par. A nota de 2 garante que tudo será pago.
    # "for" repete o bloco uma vez para cada nota da lista.
    for nota in [100, 50, 20, 10, 2]:
        # // é a divisão inteira: quantas notas cabem.
        quantidade = resto // nota

        # Só registra as notas realmente usadas.
        if quantidade > 0:
            cedulas[nota] = quantidade
            # Fica apenas o que essa nota não conseguiu cobrir.
            resto = resto % nota

    return cedulas


def carregar_imagem():
    """
    O QUÊ:   carrega a imagem de perfil.
    COMO:    procura o arquivo, abre com PhotoImage e reduz se for grande.
    POR QUÊ: PhotoImage já lê PNG, sem instalar nada.
    DEVOLVE: a imagem, ou None se não encontrar ou não conseguir abrir.
    """
    for caminho in CAMINHOS_IMAGEM:
        # Só tenta abrir se o arquivo existir.
        if os.path.exists(caminho):
            try:
                imagem = tk.PhotoImage(file=caminho)
            except tk.TclError as erro:
                # TclError: arquivo danificado ou que não é um PNG de verdade.
                # POR QUÊ mostrar: o terminal informa o motivo da falha.
                print("Não foi possível abrir a imagem:", erro)
                return None

            # Pega o maior lado para a imagem caber sem distorcer.
            maior_lado = max(imagem.width(), imagem.height())

            # Divisão inteira arredondada para cima: quantas vezes reduzir.
            fator = (maior_lado + TAMANHO_IMAGEM - 1) // TAMANHO_IMAGEM

            # subsample(3) mantém 1 a cada 3 pixels (fica 3x menor).
            if fator > 1:
                imagem = imagem.subsample(fator)
            return imagem

    # Nenhum dos caminhos existe.
    return None


# =============================================================
# 5. AÇÕES
# =============================================================
"""
As funções abaixo usam os campos e rótulos criados na seção 6.
Isso funciona porque elas só são executadas depois que a janela existe.
"""


def ler_login():
    """
    O QUÊ:   lê os campos de usuário e senha.
    COMO:    usa get() e strip(); avisa se algum estiver vazio.
    POR QUÊ: entrar() e registrar() precisam da mesma leitura.
    DEVOLVE: (conta, senha), ou None se faltar preencher.
    """
    # get() lê o campo; strip() remove espaços do começo e do fim.
    conta = entrada_conta.get().strip()
    senha = entrada_senha.get().strip()

    # Texto vazio conta como falso, então "not conta" = campo vazio.
    if not conta or not senha:
        messagebox.showwarning("Aviso", "Preencha todos os campos!")
        return None

    # Os parênteses criam uma tupla: dois valores devolvidos juntos.
    return (conta, senha)


def limpar_login():
    """
    O QUÊ:   apaga os campos de usuário e senha.
    COMO:    delete do primeiro caractere (0) até o fim (tk.END).
    POR QUÊ: a senha não deve ficar na tela.
    """
    entrada_conta.delete(0, tk.END)
    entrada_senha.delete(0, tk.END)


def registrar():
    """
    O QUÊ:   cadastra um usuário novo (botão "Cadastrar").
    COMO:    confere se o nome está livre e salva a conta com saldo inicial.
    POR QUÊ: separado do login, como na tela de teste2.
    """
    dados = ler_login()
    if dados is None:
        return
    # Separa a tupla em duas variáveis.
    conta, senha = dados

    # try: o arquivo pode estar corrompido ou bloqueado.
    try:
        contas = carregar_contas()

        if conta in contas:
            messagebox.showerror("Erro", "Usuário já cadastrado.")
            limpar_login()
            return

        # 16 bytes aleatórios viram o "sal" desta conta.
        sal = os.urandom(16).hex()

        # A senha é guardada embaralhada, nunca como texto.
        contas[conta] = {
            "sal": sal,
            "senha": embaralhar_senha(senha, sal),
            "saldo": SALDO_INICIAL,
        }
        salvar_contas(contas)
    except (OSError, ValueError, KeyError, TypeError):
        messagebox.showerror("Erro", "Problema no arquivo de contas.")
        return

    messagebox.showinfo("Sucesso", "Usuário cadastrado com sucesso!")
    limpar_login()


def entrar():
    """
    O QUÊ:   faz o login (botão "Entrar").
    COMO:    procura o usuário, confere a senha e troca de tela.
    POR QUÊ: a troca de tela na mesma janela é a do caixa original.
    """
    # global: vamos ALTERAR a variável criada fora da função.
    global usuario_atual

    dados = ler_login()
    if dados is None:
        return
    conta, senha = dados

    try:
        contas = carregar_contas()

        if conta not in contas:
            messagebox.showerror("Erro", "Usuário não encontrado.")
            return

        # Embaralha o que foi digitado e compara com o código salvo.
        if embaralhar_senha(senha, contas[conta]["sal"]) != contas[conta]["senha"]:
            messagebox.showerror("Erro", "Senha incorreta.")
            return
    except (OSError, ValueError, KeyError, TypeError):
        messagebox.showerror("Erro", "Problema no arquivo de contas.")
        return

    # Chegou aqui: login aprovado.
    usuario_atual = conta
    messagebox.showinfo("Sucesso", "Login realizado com sucesso!")
    limpar_login()

    # pack_forget esconde a tela de login; pack mostra o menu.
    tela_login.pack_forget()
    titulo.config(text="Caixa Eletrônico")
    tela_menu.pack(pady=15)

    # f"..." permite colocar variáveis dentro do texto com {}.
    rotulo_conta.config(text=f"Conta: {usuario_atual}")
    mostrar("Escolha no menu.")


def encerrar():
    """
    O QUÊ:   fecha o programa (botão "Cancelar").
    COMO:    avisa e destrói a janela principal.
    POR QUÊ: mantém o comportamento da tela de teste2.
    """
    messagebox.showinfo("Encerramento", "Você cancelou o login.")
    janela.destroy()


def mostrar_estado():
    """
    O QUÊ:   muda o texto da caixa de marcação.
    COMO:    lê a variável ligada a ela (1 = marcada, 0 = desmarcada).
    POR QUÊ: mostra a escolha feita. Ainda NÃO salva o dispositivo.
    """
    if lembrar.get():
        texto = "Desejo lembrar desse dispositivo"
    else:
        texto = "Não desejo lembrar desse dispositivo"
    caixa_lembrar.config(text=texto)


def mostrar(mensagem):
    """
    O QUÊ:   escreve na área de resultado.
    COMO:    muda o texto do rótulo com config.
    POR QUÊ: várias ações mostram mensagens; assim não repetimos código.
    """
    rotulo_resultado.config(text=mensagem)


def ler_saldo():
    """
    O QUÊ:   devolve o saldo da conta logada.
    COMO:    carrega o arquivo e acessa conta -> "saldo".
    POR QUÊ: lendo do arquivo, o valor é sempre o mais recente.
    """
    return carregar_contas()[usuario_atual]["saldo"]


def gravar_saldo(novo_saldo):
    """
    O QUÊ:   salva o novo saldo da conta logada.
    COMO:    carrega tudo, altera um valor e grava tudo.
    POR QUÊ: salvar na hora evita perder operações se o programa fechar.
    """
    contas = carregar_contas()
    contas[usuario_atual]["saldo"] = novo_saldo
    salvar_contas(contas)


def ler_valor():
    """
    O QUÊ:   lê e valida o valor digitado.
    COMO:    converte o texto em inteiro e verifica se é positivo.
    POR QUÊ: saque e depósito usam a mesma validação.
    DEVOLVE: o número, ou None se for inválido.
    """
    try:
        # int() falha com textos como "abc" ou "10,5".
        valor = int(entrada_valor.get().strip())
    except ValueError:
        messagebox.showerror("Erro", "Digite um número inteiro.")
        return None

    # Bloqueia zero e negativos (um saque negativo aumentaria o saldo).
    if valor <= 0:
        messagebox.showerror("Erro", "O valor deve ser maior que zero.")
        return None

    return valor


def ver_saldo():
    """
    O QUÊ:   mostra o saldo (opção 1).
    COMO:    usa ler_saldo e mostrar.
    POR QUÊ: o try evita que um erro de arquivo passe sem aviso.
    """
    try:
        # Os centavos são sempre ,00 porque só aceitamos inteiros.
        mostrar(f"Saldo: R$ {ler_saldo()},00")
    except (OSError, ValueError, KeyError, TypeError):
        messagebox.showerror("Erro", "Não foi possível ler o saldo.")


def sacar():
    """
    O QUÊ:   realiza um saque (opção 2).
    COMO:    valida -> confere regras -> separa notas -> grava -> mostra.
    POR QUÊ: nessa ordem, o saldo só muda se o saque for possível.
    """
    valor = ler_valor()
    # None significa que o erro já foi avisado.
    if valor is None:
        return

    # "in" verifica se o valor está na lista.
    if valor in SAQUES_PROIBIDOS:
        messagebox.showerror("Erro", f"Saque de R$ {valor} proibido.")
        return

    try:
        saldo = ler_saldo()

        # Não permite ficar negativo.
        if valor > saldo:
            messagebox.showerror("Erro", "Saldo insuficiente.")
            return

        cedulas = separar_cedulas(valor)
        if cedulas is None:
            messagebox.showerror("Erro", "Não há cédulas para esse valor.")
            return

        # Só agora o dinheiro sai da conta.
        gravar_saldo(saldo - valor)
    except (OSError, ValueError, KeyError, TypeError):
        messagebox.showerror("Erro", "Saque não realizado: erro no arquivo.")
        return

    # Monta o comprovante. \n pula uma linha.
    texto = "Saque OK!\n"

    # sorted(..., reverse=True) lista da maior nota para a menor.
    for nota in sorted(cedulas, reverse=True):
        # += acrescenta ao final do texto que já existe.
        texto += f"{cedulas[nota]}x R$ {nota}\n"

    texto += f"Saldo: R$ {saldo - valor},00"
    mostrar(texto)

    # Limpa o campo para a próxima operação.
    entrada_valor.delete(0, tk.END)


def depositar():
    """
    O QUÊ:   realiza um depósito (opção 3).
    COMO:    valida o valor, soma ao saldo e grava.
    POR QUÊ: a mensagem de sucesso só aparece após a gravação dar certo.
    """
    valor = ler_valor()
    if valor is None:
        return

    try:
        novo_saldo = ler_saldo() + valor
        gravar_saldo(novo_saldo)
    except (OSError, ValueError, KeyError, TypeError):
        messagebox.showerror("Erro", "Depósito não realizado: erro no arquivo.")
        return

    mostrar(f"Depósito OK! Saldo: R$ {novo_saldo},00")
    entrada_valor.delete(0, tk.END)


def sair():
    """
    O QUÊ:   encerra a sessão (opção 4), sem fechar a janela.
    COMO:    esquece o usuário, limpa os campos e volta ao login.
    POR QUÊ: a próxima pessoa não deve ver os dados da anterior.
    """
    global usuario_atual
    usuario_atual = ""
    messagebox.showinfo("Fim", "Até logo!")

    # Um laço limpa os quatro campos sem repetir a mesma linha.
    for campo in [entrada_conta, entrada_senha, entrada_valor, entrada_opcao]:
        campo.delete(0, tk.END)

    tela_menu.pack_forget()
    titulo.config(text="Faça seu login")
    tela_login.pack()

    # Coloca o cursor no campo Conta.
    entrada_conta.focus_set()


"""
Tabela: opção digitada -> função.
Os nomes ficam SEM parênteses: guardamos a função, sem executá-la.
POR QUÊ: substitui vários if/elif e facilita incluir novas opções.
Fica depois das funções porque elas precisam existir antes.
"""
OPCOES = {"1": ver_saldo, "2": sacar, "3": depositar, "4": sair}


def executar_opcao():
    """
    O QUÊ:   executa a opção digitada no campo.
    COMO:    procura o texto na tabela OPCOES e chama a função.
    POR QUÊ: permite usar o menu pelo teclado, como no código original.
    """
    opcao = entrada_opcao.get().strip()

    if opcao in OPCOES:
        # OPCOES[opcao] pega a função; () a executa.
        OPCOES[opcao]()
    else:
        messagebox.showerror("Erro", "Opção inválida.")


# =============================================================
# 6. INTERFACE
# =============================================================
"""
Cada elemento é criado e depois posicionado.
    Label  = texto
    Entry  = campo de digitação
    Button = botão
    Frame  = caixa que agrupa elementos
O primeiro argumento diz DENTRO de quem o elemento fica.
command=funcao (sem parênteses) define o que o clique executa.
"""

# Cria a janela principal.
janela = tk.Tk()
janela.title("Sistema de Login")
# Largura x altura, em pixels.
janela.geometry("520x650")
# Impede redimensionar, para o desenho não se desorganizar.
janela.resizable(False, False)
janela.config(bg=COR_FUNDO)

# Título. bg = cor de fundo; pady = espaço acima e abaixo.
# Guardado em uma variável para o texto mudar após o login.
titulo = tk.Label(janela, text="Faça seu login", font=("Arial", 22, "bold"), bg=COR_FUNDO)
titulo.pack(pady=10)

# ---------- Tela de login ----------
# Um Frame próprio permite esconder a tela inteira de uma vez.
tela_login = tk.Frame(janela, bg=COR_FUNDO)
tela_login.pack()

# ---------- Imagem de perfil ----------
# Fica entre o título e o texto, por ser criada antes dele.
# POR QUÊ dentro de tela_login: some junto com o login.
# A variável imagem_perfil mantém a imagem na memória;
# sem essa referência, o Tkinter pode exibir um espaço vazio.

# ---------- Diagnóstico ----------
# O QUÊ:   mostra no terminal onde o programa procura a imagem.
# COMO:    exists devolve True se o arquivo existe e False se não existe.
# POR QUÊ: ajuda a descobrir por que a imagem não foi encontrada.
# Depois de resolver o problema, este bloco pode ser apagado.
print("Programa em:", PASTA)
for caminho in CAMINHOS_IMAGEM:
    print(caminho, "->", os.path.exists(caminho))

imagem_perfil = carregar_imagem()

if imagem_perfil is not None:
    tk.Label(tela_login, image=imagem_perfil, bg=COR_FUNDO).pack()
else:
    # Avisa na tela, sem impedir o uso do caixa.
    tk.Label(tela_login, text="(Profile.png não encontrada)", bg=COR_FUNDO).pack()

# ---------- Campos (visual da tela de teste2) ----------
tk.Label(tela_login, text="Usuário", bg=COR_FUNDO).pack(pady=(10, 0))
entrada_conta = tk.Entry(tela_login, width=28)
entrada_conta.pack(pady=5)

tk.Label(tela_login, text="Senha", bg=COR_FUNDO).pack()
# show="•" esconde os caracteres da senha.
entrada_senha = tk.Entry(tela_login, show="•", width=28)
entrada_senha.pack(pady=5)

# ---------- Botões lado a lado ----------
botoes_login = tk.Frame(tela_login, bg=COR_FUNDO)
botoes_login.pack(pady=20)
# side="left" coloca um botão ao lado do outro.
tk.Button(botoes_login, text="Entrar", width=12, command=entrar).pack(side="left", padx=5)
tk.Button(botoes_login, text="Cadastrar", width=12, command=registrar).pack(side="left", padx=5)
tk.Button(botoes_login, text="Cancelar", width=12, command=encerrar).pack(side="left", padx=5)

# ---------- Parte de baixo ----------
rodape = tk.Frame(tela_login, bg=COR_FUNDO)
rodape.pack()

# IntVar guarda o número da caixa de marcação (1 ou 0).
lembrar = tk.IntVar()
caixa_lembrar = tk.Checkbutton(rodape, text="(deseja lembrar desse dispositivo?)",
                               variable=lembrar, command=mostrar_estado,
                               bg=COR_FUNDO, activebackground=COR_FUNDO)
# select() deixa a caixa marcada ao abrir.
caixa_lembrar.select()
caixa_lembrar.pack(side="left", padx=10)

# Apenas texto: a recuperação de senha ainda não existe.
tk.Label(rodape, text="Esqueceu a senha?", bg=COR_FUNDO).pack(side="left", padx=10)

# ---------- Tela do menu ----------
# Não recebe pack agora: só aparece depois do login.
tela_menu = tk.Frame(janela, bg=COR_FUNDO)

# Começa sem texto; entrar() preenche.
rotulo_conta = tk.Label(tela_menu, font=("Arial", 12, "bold"), bg=COR_FUNDO)
rotulo_conta.pack(pady=5)
tk.Label(tela_menu, text="Valor (R$):", bg=COR_FUNDO).pack()
entrada_valor = tk.Entry(tela_menu, width=25)
entrada_valor.pack(pady=5)

# Frame separado para organizar os botões em grade 2x2.
botoes = tk.Frame(tela_menu, bg=COR_FUNDO)
botoes.pack(pady=10)
# row = linha, column = coluna (começam em 0); padx/pady = espaçamento.
tk.Button(botoes, text="1 - Saldo", width=16, command=ver_saldo).grid(row=0, column=0, padx=5, pady=5)
tk.Button(botoes, text="2 - Sacar", width=16, command=sacar).grid(row=0, column=1, padx=5, pady=5)
tk.Button(botoes, text="3 - Depositar", width=16, command=depositar).grid(row=1, column=0, padx=5, pady=5)
tk.Button(botoes, text="4 - Sair", width=16, command=sair).grid(row=1, column=1, padx=5, pady=5)

# Área das mensagens. justify alinha à esquerda;
# wraplength quebra a linha ao passar de 460 pixels.
rotulo_resultado = tk.Label(tela_menu, bg=COR_FUNDO, font=("Arial", 11), justify="left", wraplength=460)
rotulo_resultado.pack(pady=15)

# pady=(10, 0): 10 pixels acima e nenhum abaixo.
tk.Label(tela_menu, text="Opção (1/2/3/4):", bg=COR_FUNDO).pack(pady=(10, 0))
entrada_opcao = tk.Entry(tela_menu, width=8)
entrada_opcao.pack(pady=5)
tk.Button(tela_menu, text="Executar", command=executar_opcao).pack(pady=5)

# Cursor já começa no campo Conta.
entrada_conta.focus_set()

# mainloop mantém a janela aberta, esperando cliques e digitação.
# Deve ser a última linha.
janela.mainloop()