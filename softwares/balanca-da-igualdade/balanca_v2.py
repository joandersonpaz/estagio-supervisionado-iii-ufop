# Versão 2 (30/11/2026) - ajustes para a aplicação em sala:
#  - janela mais baixa (cabe em projetor 1280x720 e notebook com escala de 125%);
#  - quando só um lado foi alterado, a equação aparece com "≠" (a igualdade quebrou);
#  - Reiniciar/Aplicar não interrompem a animação no meio (evitava estado inconsistente);
#  - brilho do prato some quando a equação termina;
#  - aceita a = 1 (ex.: x + 5 = 12) e tecla Enter nos campos;
#  - itens em várias fileiras quando são muitos (não saem do prato);
#  - mensagem final com a 5ª pergunta-guia: "Confere?".
import tkinter as tk
import math


def termo_x(a):                                                 # "x" quando a = 1, "ax" nos demais casos
    return "x" if a == 1 else f"{a}x"

class BalancaApp:                                               # Criando o molde da balança
    def __init__(self, root):                                   # função balança, rodando o metodo para criar o objeto e guardando tudo que sera usado
        self.root = root                                        # guaradando a janela principal
        # ---- Configurações da Janela( interface grafica) ----
        self.root.title("A Balança da Igualdade")               # texto da barra
        self.root.geometry("920x700")                           # largura x altura em pixels (v2: era 820, cortava em projetor)
        self.root.configure(bg="#eef2f7")                     # cor de fundo
        self.root.resizable(False, False)                       # bloqueando o redimensionamento

        # ---- Estado da equação ----
        self.a = 2; self.b = 3; self.c = 11                     # guardando o estado da equação
        self.eq_esq_texto = ""; self.eq_dir_texto = ""          
        self.esq_x = 0; self.esq_c = 0                          # atributo de x e constantes na esquerda
        self.dir_x = 0; self.dir_c = 0                          # atributo de x e constantes na direita

        # ---- Estado do fluxo ----
        self.angulo = 0.0                                       # Atributo do angulo
        self.lado_feito = None                                  # string sentinela "esq" ou "dir"
        self.fase = "sub"                                       # "sub" | "div" | "fim"
        self.bloqueado = False                                  #Evitar clicques duplos
        self.op_flutuante = None

        self.setup_ui()                                         # montando a interface inteira
        self.carregar_equacao(self.a, self.b, self.c)           # configura a equação

    # ============================================================
    #  BLOCO DA INTERFACE
    # ============================================================
    def setup_ui(self):
        tk.Label(self.root, text="⚖  A Balança da Igualdade",                          # Texto estático, criando um widget(elementos da tela) de texto "⚖  A Balança da Igualdade"
                 font=("Arial", 20, "bold"),                                            # configuração da fonte
                 bg="#eef2f7", fg="#1e3a5f").pack(pady=(8, 2))                   # bg - cor de fundo, fg - cor da fonte , pady - posicionamento

        # ---- Entrada de valores ----
        inp = tk.Frame(self.root, bg="#eef2f7"); inp.pack(pady=4)                     # agrupa outros widgets(elementos da tela) - inp esta guardando as 3 variaveis qeu vamos mexer depois
        ee = {"width": 4, "font": ("Arial", 14), "justify": "center",                   # dicionario que sera usado para uns argumentos recorrentes ( largura de caracteres, centralização do tesxto, ...)
              "bd": 1, "relief": "solid", "bg": "white"}

        def lbl(t):                                                                     # criando a função apenas para diferenciar o label usado no rotulo
            tk.Label(inp, text=t, font=("Arial", 12),
                     bg="#eef2f7", fg="#2c3e50").pack(side="left", padx=2)
        # ---- criando os campos ----
        lbl("Equação:")
        self.entry_a = tk.Entry(inp, **ee); self.entry_a.pack(side="left", padx=2)      # Campo de digitação variavel a , posicionamento na tela,coloca à esquerda, # 2px horizontal
        lbl("x +")
        self.entry_b = tk.Entry(inp, **ee); self.entry_b.pack(side="left", padx=2)      # Campo de digitação variavel b
        lbl("=")
        self.entry_c = tk.Entry(inp, **ee); self.entry_c.pack(side="left", padx=2)      # Campo de digitação variavel c
        # ---- Criando o botão clicavel ----     
        tk.Button(inp, text="Aplicar", font=("Arial", 11, "bold"),                      # Botão clicável
                  bg="#27ae60", fg="white", bd=0, cursor="hand2", padx=10,
                  command=self.ler_input).pack(side="left", padx=10)
        for entry in (self.entry_a, self.entry_b, self.entry_c):                        # v2: Enter também aplica
            entry.bind("<Return>", lambda e: self.ler_input())

        # ---- Display da equação ----
        eq_frame = tk.Frame(self.root, bg="white",
                            highlightbackground="#2c3e50", highlightthickness=2)
        eq_frame.pack(pady=6, padx=40, fill="x")
        self.eq_label = tk.Label(eq_frame, text="",
                                 font=("Courier New", 28, "bold"),
                                 bg="white", fg="#2c3e50")
        self.eq_label.pack(pady=8)

        # ---- Canvas com a balança ----
        self.canvas = tk.Canvas(self.root, width=900, height=380,                     # desenho e pintura da balança
                                bg="#eef2f7", highlightthickness=0)
        self.canvas.pack()

        # ---- Botões ----
        bf = tk.Frame(self.root, bg="#eef2f7"); bf.pack(pady=4)
        estilo = {"font": ("Arial", 12, "bold"), "width": 22, "height": 2,              # dicionario para padronizando os botoes 
                  "bd": 0, "cursor": "hand2"}

        self.btn_sub = tk.Button(bf, text="−", bg="#e74c3c", fg="white",
                                 command=self.fazer_sub, **estilo)
        self.btn_sub.grid(row=0, column=0, padx=6)                                      # organiza em linhas e colunas

        self.btn_div = tk.Button(bf, text="÷", bg="#3498db", fg="white",
                                 command=self.fazer_div, state="disabled", **estilo)
        self.btn_div.grid(row=0, column=1, padx=6)

        tk.Button(bf, text="↺  Reiniciar", bg="#95a5a6", fg="white",
                  command=self.reiniciar, **estilo).grid(row=0, column=2, padx=6)

        self.msg = tk.Label(self.root, text="", font=("Arial", 14, "italic"),           # mensagem interna
                            bg="#eef2f7", fg="#7f8c8d",
                            wraplength=860, justify="center")
        self.msg.pack(pady=6, padx=20)

    # ============================================================
    #  ENTRADA / CARREGAMENTO
    # ============================================================
    def ler_input(self):                                                        # entrada das variaveis, recomendação para escolha dos dados para facilitar a compreesão com uma solução inteira
        if self.bloqueado:                                                      # v2: não troca a equação no meio de uma animação
            return
        try:
            a = int(self.entry_a.get())
            b = int(self.entry_b.get())
            c = int(self.entry_c.get())
            if a < 1 or b < 0 or c <= b or (c - b) % a != 0 or (a == 1 and b == 0):
                raise ValueError
            self.carregar_equacao(a, b, c)
        except ValueError:
            self.msg.config(
                text="Use inteiros com:  a ≥ 1,  b ≥ 0,  c > b,  "
                     "e (c−b) divisível por a  (para dar solução inteira).",
                fg="#e74c3c")

    def carregar_equacao(self, a, b, c):                                        # configuração da equação
        self.a, self.b, self.c = a, b, c                                        # atribuição dos valores
        self.eq_esq_texto = f"{termo_x(a)} + {b}" if b > 0 else termo_x(a)                # condicional apra montar a equação, com ou sem a variavel b
        self.eq_dir_texto = str(c)                                              # guardando a contante interia como string, apenas por estilo
        self.esq_x, self.esq_c = a, b                                           # itens no prato esquerdo ( desenho)
        self.dir_x, self.dir_c = 0, c                                           # itens no prato direito   ( desenho)
        #---- reset do estado de fluxo: para nova equação ----
        self.lado_feito = None                                                          # operação ainda nao foi aplicada
        self.fase = "sub" if b > 0 else "div"                                           # se tem a constate, primeira operação é a subtração, se não vai para a divisão
        self.angulo = 0.0                                                               # balança equilibrada
        self.op_flutuante = None                                                        # ainda sem operação no topo
        self.bloqueado = False                                                          # aceita os cliques
        #---- sincroniza os campos de entrada ----

        for entry, val in ((self.entry_a, a), (self.entry_b, b), (self.entry_c, c)):    # validação para ver se os dados de entrada são rejeitados, retornando ao inicial
            entry.delete(0, "end"); entry.insert(0, str(val))

        if b > 0:                                                                       # preocupação pedagogica, alteração na cor do texto e botão para indicar a primeira ação do aluno
            self.btn_sub.config(text=f"− {b}   •  lado esquerdo", state="normal")
            self.btn_div.config(text=f"÷ {a}", state="disabled")                        # botão da divisao nasce desabilitado se tem a constante b
        else:
            self.btn_sub.config(text=f"− {b}", state="disabled")                        # se não tem b, subtração desabilitado
            self.btn_div.config(text=f"÷ {a}   •  lado esquerdo", state="normal")       # se não tem b, divisão nasce habilitado

        self.atualizar_eq()                                                             # comandos para redesenhar tudo a partir dos novos estados
        self.desenhar()
        self.msg.config(text="O que você quer fazer nos DOIS lados?", fg="#7f8c8d")
        #---- estado matematico e texto na tela ----
    def atualizar_eq(self):
        sinal = "≠" if self.lado_feito is not None else "="                             # v2: só um lado mudou → a igualdade quebrou
        texto = f"{self.eq_esq_texto}   {sinal}   {self.eq_dir_texto}"                  # juntando os dois lados da equação
        cor = "#e74c3c" if self.lado_feito is not None else "#2c3e50"              # configuração da coloração
        self.eq_label.config(text=texto, fg=cor)                                        # altera o label em tempo real

    # ============================================================
    #  DESENHO - foi pensado a ordem de layout, para os pratos não ficarem por cima dos travessoes e parecerem soltos.
    # ============================================================
    def _lado_destacado(self):                                  #lógica de decidir qual lado destacar
        """Lado que DEVE receber a próxima operação."""
        if self.lado_feito is None:
            return "esq"
        return "dir"
    #----calcular posições-chave---- , o canvas usa o oposto do plano cartesiano em y crescendo para baixo, ja para x cresce para a direita.

    def desenhar(self):
        c = self.canvas
        c.delete("all")                                 # sempre que tem uma alteração, foi optado por apagar tudo e mudar apenas o desenho da alteração.

        cx, cy = 450, 115                               # pivo da balança (v2: era 130)
        L = 300                                         # comprimento do braço(travessão)
        altura_fio = 100
        largura_prato = 120
    #----aplicar trigonometria para inclinação----
        theta = math.radians(self.angulo)               # angulo de inclinação em radianos
        ex = cx - L * math.cos(theta)                   # ponta esquerda do travessão ex, ey
        ey = cy - L * math.sin(theta)                   
        dx = cx + L * math.cos(theta)                   # ponta direita do travessão dx, dy
        dy = cy + L * math.sin(theta)

        base_y = 335                                    # v2: era 380
    #----descobrir qual lado destacar----
        destacado = self._lado_destacado()              # lógica de decidir qual lado destacar

        # --- Base ( fundo)---
        #  desenha uma elipse inscrita no retângulo definido pelos dois pontos
        c.create_oval(cx-110, base_y+18, cx+110, base_y+38,
                      fill="#d5dbdb", outline="")
        #quatro pontos formam um trapézio — a base da balança
        c.create_polygon(cx-95, base_y, cx+95, base_y,                          
                         cx+65, base_y+25, cx-65, base_y+25,
                         fill="#5d6d7e", outline="#2c3e50", width=2)

        # --- Poste ( fundo)---
        # Retângulo delimitado por dois cantos opostos : superior-esquerdo e inferior-direito
        c.create_rectangle(cx-9, cy, cx+9, base_y,
                           fill="#7f8c8d", outline="#2c3e50", width=1)
        c.create_rectangle(cx-6, cy, cx-1, base_y,
                           fill="#aab7b8", outline="")

        # --- Glow do prato (sensação de movimento)---
        if not self.bloqueado and self.fase != "fim":   # v2: sem brilho quando não há mais nada a fazer
            cor_glow = "#ffe0b2" if self.fase == "sub" else "#cce5ff"
            if destacado == "esq":
                gx, gy = ex, ey + altura_fio
            else:
                gx, gy = dx, dy + altura_fio
            c.create_oval(gx-largura_prato-18, gy-45,
                          gx+largura_prato+18, gy+55,
                          fill=cor_glow, outline="")

        # --- Fios ---
        c.create_line(ex, ey, ex, ey+altura_fio, fill="#2c3e50", width=2)
        c.create_line(dx, dy, dx, dy+altura_fio, fill="#2c3e50", width=2)
        for gx, gy in [(ex, ey), (dx, dy)]:
            c.create_oval(gx-4, gy-4, gx+4, gy+4,
                          fill="#2c3e50", outline="")

        # --- Pratos ---
        for px, py, lado in [(ex, ey+altura_fio, "esq"),
                              (dx, dy+altura_fio, "dir")]:
            c.create_oval(px-largura_prato-6, py+6,
                          px+largura_prato+6, py+20,
                          fill="#d5dbdb", outline="")
            c.create_arc(px-largura_prato, py,
                         px+largura_prato, py+38,
                         start=180, extent=180,                                     # vale a observação , no Tkinter os ângulos são medidos no sentido anti-horário a partir do leste, apesar do y invertido.
                         fill="#aab7b8", outline="#2c3e50",
                         width=2, style="pieslice")
            c.create_line(px-largura_prato+5, py+3,
                          px+largura_prato-5, py+3,
                          fill="#d5dbdb", width=2)
            c.create_line(px-largura_prato, py,
                          px+largura_prato, py,
                          fill="#2c3e50", width=2)

        # --- Itens( dentro do prato) ---
        self.desenhar_itens(ex, ey+altura_fio, "esq")
        self.desenhar_itens(dx, dy+altura_fio, "dir")

        # --- Travessão + pivô( por cima de tudo)---
        c.create_line(ex, ey, dx, dy,
                      fill="#34495e", width=9, capstyle="round")
        c.create_line(ex, ey-2, dx, dy-2,
                      fill="#5d6d7e", width=2)
        c.create_oval(cx-15, cy-15, cx+15, cy+15,
                      fill="#1b2631", outline="#2c3e50", width=2)
        c.create_oval(cx-6, cy-6, cx+6, cy+6,
                      fill="#7f8c8d", outline="")

        # --- Rótulos das expressoes---
        c.create_text(ex, ey+altura_fio+80, text=self.eq_esq_texto,
                      font=("Courier New", 16, "bold"), fill="#2c3e50")
        c.create_text(dx, dy+altura_fio+80, text=self.eq_dir_texto,
                      font=("Courier New", 16, "bold"), fill="#2c3e50")

        # --- Operação flutuante ---
        if self.op_flutuante:
            tw = 360
            c.create_rectangle(cx-tw/2, 12, cx+tw/2, 52,
                               fill="#fff3cd", outline="#e67e22", width=2)
            c.create_text(cx, 32, text=self.op_flutuante,
                          font=("Arial", 18, "bold"), fill="#a04000")

   # logica feita para caber quantidades diferentes de itens na mesma panela, sem que fiquem deformados.
   # logica: Quatro faixas de quantidade, cada uma com um par
    def desenhar_itens(self, cx, base_y, lado):
        n_x = self.esq_x if lado == "esq" else self.dir_x
        n_c = self.esq_c if lado == "esq" else self.dir_c
        total = n_x + n_c
        if total == 0:
            return
        if total <= 6:    tam, gap = 22, 6
        elif total <= 10: tam, gap = 15, 4
        elif total <= 16: tam, gap = 11, 3
        else:             tam, gap = 7, 2

        # v2: quando os itens não cabem em uma fileira, empilha em fileiras (antes saíam do prato)
        por_fileira = max(1, int((230 + gap) // (tam + gap)))

        def posicao(i):                                     # canto superior esquerdo do i-ésimo item
            fila, col = divmod(i, por_fileira)
            na_fila = min(por_fileira, total - fila * por_fileira)
            largura = na_fila * (tam + gap) - gap
            return cx - largura / 2 + col * (tam + gap), base_y - tam - 3 - fila * (tam + gap)

        for i in range(n_x):
            x, y0 = posicao(i)
            self.canvas.create_rectangle(x, y0, x+tam, y0+tam,
                                         fill="#e67e22", outline="#a04000", width=2)
            self.canvas.create_rectangle(x+2, y0+2, x+tam-2, y0+tam-2,
                                         fill="#f39c12", outline="")
            if tam >= 12:
                self.canvas.create_text(x+tam/2, y0+tam/2, text="x",
                                        font=("Arial", int(tam*0.7), "bold"),
                                        fill="white")
        for i in range(n_c):
            x, y0 = posicao(n_x + i)
            self.canvas.create_oval(x, y0, x+tam, y0+tam,
                                    fill="#3498db", outline="#1a5276", width=2)
            self.canvas.create_oval(x+2, y0+2, x+tam-2, y0+tam-2,
                                    fill="#5dade2", outline="")
            if tam >= 12:
                self.canvas.create_text(x+tam/2, y0+tam/2, text="1",
                                        font=("Arial", int(tam*0.65), "bold"),
                                        fill="white")

    # ============================================================
    #  ANIMAÇÃO
    # ============================================================
    def animar_para(self, alvo, duracao_ms=500, callback=None):
        fps = 60
        intervalo = max(15, 1000 // fps)
        passos = max(1, duracao_ms // intervalo)
        inicio = self.angulo
        delta = alvo - inicio
    # Loop recursivo, sem o uso do for para executar os passos da animação
        def passo(i):
            if i > passos:
                self.angulo = alvo
                self.desenhar()
                if callback: callback()
                return
            t = i / passos
            #movimento natural - recuso utilizado para suavizar o movimento, ease-in-out.
            t_suave = t * t * (3 - 2 * t)
            self.angulo = inicio + delta * t_suave
            self.desenhar()
            self.root.after(intervalo, lambda: passo(i + 1))

        passo(1)

    def animar_com_balanco(self, alvo, callback=None):
        self.animar_para(alvo - 4, 220, lambda:
            self.animar_para(alvo + 3, 180, lambda:
                self.animar_para(alvo - 2, 150, lambda:
                    self.animar_para(alvo, 180, callback))))

    # ============================================================
    #  FLUXO – SUBTRAÇÃO
    # ============================================================
    #  um botão para dois comportamentos. Mesmo botão. Mesma função. Estado interno diferente.
    def fazer_sub(self):                                                        
        if self.bloqueado or self.fase != "sub":
            return
        # Validação só no passo 1 (quando ninguém foi alterado ainda)
        if self.lado_feito is None and self.esq_c <= 0:
            return
        n = self.b
        # Qual lado vai rodar , "None" - Nada foi feito ainda	Passo 1
        if self.lado_feito is None:
            # PASSO 1 — só o lado esquerdo
            self.bloqueado = True
            self.esq_c -= n
            self.eq_esq_texto = termo_x(self.a)
            self.op_flutuante = f"− {n}   no lado esquerdo"
            self.atualizar_eq()
            self.desenhar()
            self.animar_para(14, 650, lambda: self._fim_sub_passo1(n))
        else:
            # PASSO 2 — lado direito → equilibra
            self.bloqueado = True
            self.dir_c -= n
            self.eq_dir_texto = str(self.dir_c)
            self.op_flutuante = f"− {n}   no lado direito"
            self.atualizar_eq()
            self.desenhar()
            self.animar_com_balanco(0, lambda: self._fim_sub_passo2(n))
    # Enquanto bloqueado = True, qualquer clique é ignorado pelo return precoce.
    def _fim_sub_passo1(self, n):
        self.op_flutuante = None
        self.lado_feito = "esq"
        self.atualizar_eq()                                             # v2: atualiza "=" / "≠" quando o passo termina
        self.desenhar()
        self.msg.config(
            text="⚠  A balança DESEQUILIBROU! Se só um lado mudou, a igualdade "
                 "se quebrou. Para equilibrar, faça a MESMA operação do outro lado.",
            fg="#e74c3c")
        self.btn_sub.config(text=f"− {n}   •  lado direito")
        self.bloqueado = False

    def _fim_sub_passo2(self, n):
        self.op_flutuante = None
        self.lado_feito = None
        self.atualizar_eq()                                             # v2: atualiza "=" / "≠" quando o passo termina
        self.btn_sub.config(text=f"− {n}", state="disabled")
        if self.a == 1:                                                         # v2: com a = 1 a equação já está resolvida
            self.fase = "fim"
            self.desenhar()
            self.mensagem_final()
            self.bloqueado = False
            return
        self.fase = "div"
        self.desenhar()
        tx = termo_x(self.a)
        self.msg.config(
            text=f"✔  Equilibrada de novo!   {tx} + {n} − {n}  =  "
                 f"{self.c} − {n}   →   {tx} = {self.dir_c}.   "
                 f"Agora o {self.a} está multiplicando o x: divida os DOIS lados por {self.a}.",
            fg="#27ae60")
        self.btn_div.config(text=f"÷ {self.a}   •  lado esquerdo", state="normal")
        self.bloqueado = False

    def mensagem_final(self):                                                   # v2: fecha com a 5ª pergunta-guia ("Confere?")
        x = self.dir_c
        conta = f"{self.a}·{x}" if self.a > 1 else f"{x}"
        if self.b > 0:
            conta += f" + {self.b}"
        self.msg.config(
            text=f"🎉  x = {x}!   Confere?  {conta} = {self.c} ✔   "
                 f"Em momento nenhum 'passamos' nada para o outro lado: "
                 f"fizemos a MESMA operação nos DOIS lados.",
            fg="#27ae60")

    # ============================================================
    #  FLUXO – DIVISÃO
    # ============================================================
    def fazer_div(self):
        if self.bloqueado or self.fase != "div":
            return
        # Validação só no passo 1
        if self.lado_feito is None and (self.esq_x < 2 or self.esq_c != 0):
            return
        n = self.a

        if self.lado_feito is None:
            # PASSO 1 — só o lado esquerdo
            self.bloqueado = True
            self.esq_x //= n
            self.eq_esq_texto = "x"
            self.op_flutuante = f"÷ {n}   no lado esquerdo"
            self.atualizar_eq()
            self.desenhar()
            self.animar_para(14, 650, lambda: self._fim_div_passo1(n))
        else:
            # PASSO 2 — lado direito → equilibra
            self.bloqueado = True
            self.dir_c //= n
            self.eq_dir_texto = str(self.dir_c)
            self.op_flutuante = f"÷ {n}   no lado direito"
            self.atualizar_eq()
            self.desenhar()
            self.animar_com_balanco(0, lambda: self._fim_div_passo2(n))

    def _fim_div_passo1(self, n):
        self.op_flutuante = None
        self.lado_feito = "esq"
        self.atualizar_eq()                                             # v2: atualiza "=" / "≠" quando o passo termina
        self.desenhar()
        self.msg.config(
            text="⚠  Desequilibrou de novo! Divida o lado direito pelo MESMO "
                 "número para restabelecer a igualdade.",
            fg="#e74c3c")
        self.btn_div.config(text=f"÷ {n}   •  lado direito")
        self.bloqueado = False

    def _fim_div_passo2(self, n):
        self.op_flutuante = None
        self.lado_feito = None
        self.atualizar_eq()                                             # v2: atualiza "=" / "≠" quando o passo termina
        self.fase = "fim"
        self.desenhar()
        self.mensagem_final()
        self.btn_div.config(text=f"÷ {n}", state="disabled")
        self.bloqueado = False

    # ============================================================
    #  RESET
    # ============================================================
    def reiniciar(self):
        if self.bloqueado:                                      # v2: espera a animação terminar
            return
        self.angulo = 0.0
        self.carregar_equacao(self.a, self.b, self.c)


if __name__ == "__main__":          # proteção
    root = tk.Tk()                  # Criando a janela principal do Tkinter
    app = BalancaApp(root)          # criando a  interface inteira e configurando o estado
    root.mainloop()                 # responsavel pelo loop de ações do programa, aguardar as ações