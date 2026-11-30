"""
GeoCenso Geral - Modo Pesquisa Numérica (8º ano)
A média como ponto de equilíbrio.

Joanderson Rodrigues Paz - Estágio Supervisionado III
Baseado no GeoCenso (oficinas MIF218). Python 3 + tkinter, sem bibliotecas externas.

Como usar:
  1. Configure título, pergunta, unidade e a faixa da reta (mín. e máx.) e clique em "Aplicar".
  2. Digite cada resposta e tecle Enter: ela vira uma bolinha sobre a reta.
  3. Arraste o triângulo vermelho (apoio) até a reta ficar equilibrada: esse ponto é a média.
  4. Ligue Moda, Média, Mediana e Amplitude quando quiser mostrar cada medida.
  5. "E se?" acrescenta um valor extremo; "Montar classes" agrupa os dados em faixas.
"""
import csv
import math
import tkinter as tk
from collections import Counter
from tkinter import filedialog, messagebox

COR_FUNDO = "#f4f4f4"
COR_PAINEL = "#e0e0e0"
COR_BOLA = "#4682B4"
COR_MODA = "#FF8C00"
COR_FULCRO = "#DC143C"
COR_OK = "#2E8B57"
COR_REGUA = "#8B5A2B"


def fmt(v):
    """Número no formato brasileiro, sem casas decimais desnecessárias."""
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def ler_numero(txt):
    return float(txt.strip().replace(",", "."))


def media(vals):
    return sum(vals) / len(vals)


def mediana(vals):
    s = sorted(vals)
    n = len(s)
    if n % 2 == 1:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / 2


def modas(vals):
    """Lista de modas; lista vazia quando não há moda (todos com a mesma frequência)."""
    cont = Counter(round(v, 6) for v in vals)
    maior = max(cont.values())
    resultado = sorted(k for k, f in cont.items() if f == maior)
    if len(resultado) == len(cont) and len(cont) > 1:
        return []
    return resultado


class GeoCensoGeral:
    W, H = 820, 450       # tamanho do quadro de desenho
    ESQ, DIR = 70, 750     # início e fim da reta (em pixels)
    BASE_Y = 290           # altura da reta quando equilibrada
    R = 9                  # raio das bolinhas

    def __init__(self, root):
        self.root = root
        self.root.title("GeoCenso Geral: Pesquisa Numérica - A média como ponto de equilíbrio")
        self.root.geometry("1160x760+0+0")
        self.root.configure(bg=COR_FUNDO)

        self.valores = []
        self.vmin, self.vmax = 0.0, 10.0
        self.fulcro = 5.0
        self.arrastando = False
        self.animando = False

        self.titulo = tk.StringVar(value="Pesquisa da turma")
        self.pergunta = tk.StringVar(value="Quantos copos de água você bebe por dia?")
        self.unidade = tk.StringVar(value="copos")

        self.ver_moda = tk.BooleanVar(value=False)
        self.ver_media = tk.BooleanVar(value=False)
        self.ver_mediana = tk.BooleanVar(value=False)
        self.ver_amplitude = tk.BooleanVar(value=False)

        self.montar_tela()
        self.redesenhar()

    # ======================= TELA =======================
    def montar_tela(self):
        topo = tk.Frame(self.root, bg=COR_FUNDO)
        topo.pack(pady=(10, 0))
        tk.Label(topo, textvariable=self.titulo, font=("Arial", 18, "bold"), bg=COR_FUNDO).pack()
        tk.Label(topo, textvariable=self.pergunta, font=("Arial", 13), bg=COR_FUNDO, fg="#555").pack()

        # --- configuração da pesquisa ---
        cfg = tk.Frame(self.root, bg=COR_PAINEL, padx=8, pady=6)
        cfg.pack(fill=tk.X, padx=10, pady=6)
        self.ent_titulo = self._campo(cfg, "Título:", self.titulo.get(), 22)
        self.ent_pergunta = self._campo(cfg, "Pergunta:", self.pergunta.get(), 32)
        self.ent_unidade = self._campo(cfg, "Unidade:", self.unidade.get(), 8)
        self.ent_min = self._campo(cfg, "Mín.:", fmt(self.vmin), 5)
        self.ent_max = self._campo(cfg, "Máx.:", fmt(self.vmax), 5)
        tk.Button(cfg, text="Aplicar", command=self.aplicar_config, bg="#666", fg="white").pack(side=tk.LEFT, padx=6)
        tk.Button(cfg, text="Salvar CSV", command=self.salvar_csv).pack(side=tk.RIGHT, padx=6)

        # --- rodapé (empacotado antes do centro para nunca ficar escondido) ---
        rod = tk.Frame(self.root, bg=COR_PAINEL, pady=6)
        rod.pack(side=tk.BOTTOM, fill=tk.X)
        self.lbl_equilibrio = tk.Label(rod, text="", font=("Arial", 12, "bold"), bg=COR_PAINEL)
        self.lbl_equilibrio.pack()
        self.lbl_medidas = tk.Label(rod, text="", font=("Arial", 12), bg=COR_PAINEL)
        self.lbl_medidas.pack()

        centro = tk.Frame(self.root, bg=COR_FUNDO)
        centro.pack(fill=tk.BOTH, expand=True, padx=10)

        # --- painel esquerdo ---
        pe = tk.Frame(centro, bg=COR_PAINEL, padx=12, pady=10, relief="ridge", bd=2)
        pe.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(pe, text="Coletar respostas", font=("Arial", 12, "bold"), bg=COR_PAINEL).pack(anchor="w")
        linha = tk.Frame(pe, bg=COR_PAINEL)
        linha.pack(anchor="w", pady=4)
        self.ent_valor = tk.Entry(linha, width=8, font=("Arial", 13))
        self.ent_valor.pack(side=tk.LEFT)
        self.ent_valor.bind("<Return>", lambda e: self.adicionar())
        tk.Button(linha, text="Adicionar", command=self.adicionar, bg=COR_BOLA, fg="white").pack(side=tk.LEFT, padx=4)

        tk.Button(pe, text="Desfazer última", width=22, command=self.desfazer).pack(pady=2)
        tk.Button(pe, text="E se? (valor extremo)", width=22, command=self.e_se, bg="#8A2BE2", fg="white").pack(pady=2)
        tk.Button(pe, text="Limpar dados", width=22, command=self.limpar, bg="#999", fg="white").pack(pady=2)

        tk.Label(pe, text="Mostrar medidas", font=("Arial", 12, "bold"), bg=COR_PAINEL).pack(anchor="w", pady=(14, 2))
        for txt, var in (("Moda", self.ver_moda), ("Média (ponto de equilíbrio)", self.ver_media),
                         ("Mediana", self.ver_mediana), ("Amplitude", self.ver_amplitude)):
            tk.Checkbutton(pe, text=txt, variable=var, bg=COR_PAINEL, font=("Arial", 11),
                           command=self.redesenhar).pack(anchor="w")
        tk.Button(pe, text="Equilibrar a reta", width=22, command=self.equilibrar, bg=COR_OK, fg="white").pack(pady=(8, 2))

        tk.Label(pe, text="Classes", font=("Arial", 12, "bold"), bg=COR_PAINEL).pack(anchor="w", pady=(14, 2))
        linha2 = tk.Frame(pe, bg=COR_PAINEL)
        linha2.pack(anchor="w")
        tk.Label(linha2, text="Tamanho da faixa:", bg=COR_PAINEL).pack(side=tk.LEFT)
        self.ent_faixa = tk.Entry(linha2, width=5)
        self.ent_faixa.insert(0, "2")
        self.ent_faixa.pack(side=tk.LEFT, padx=4)
        tk.Button(pe, text="Montar classes", width=22, command=self.montar_classes).pack(pady=4)


        # --- quadro de desenho ---
        self.cv = tk.Canvas(centro, width=self.W, height=self.H, bg="white", relief="solid", bd=1)
        self.cv.pack(side=tk.LEFT, padx=10)
        self.cv.bind("<Button-1>", self.clicar)
        self.cv.bind("<B1-Motion>", self.arrastar)
        self.cv.bind("<ButtonRelease-1>", self.soltar)

        self.ent_valor.focus_set()

    def _campo(self, pai, rotulo, valor, largura):
        tk.Label(pai, text=rotulo, bg=COR_PAINEL).pack(side=tk.LEFT, padx=(6, 2))
        e = tk.Entry(pai, width=largura)
        e.insert(0, valor)
        e.pack(side=tk.LEFT)
        return e

    # ======================= DADOS =======================
    def aplicar_config(self):
        try:
            novo_min = ler_numero(self.ent_min.get())
            novo_max = ler_numero(self.ent_max.get())
        except ValueError:
            messagebox.showerror("Configuração", "Mín. e máx. precisam ser números.")
            return
        if novo_min >= novo_max:
            messagebox.showerror("Configuração", "O mínimo precisa ser menor que o máximo.")
            return
        fora = [v for v in self.valores if not novo_min <= v <= novo_max]
        if fora:
            if not messagebox.askyesno("Configuração",
                                       f"{len(fora)} resposta(s) ficam fora da nova faixa. Apagar todos os dados?"):
                return
            self.valores = []
        self.titulo.set(self.ent_titulo.get())
        self.pergunta.set(self.ent_pergunta.get())
        self.unidade.set(self.ent_unidade.get())
        self.vmin, self.vmax = novo_min, novo_max
        self.fulcro = (novo_min + novo_max) / 2
        self.redesenhar()

    def adicionar(self):
        txt = self.ent_valor.get()
        if not txt.strip():
            return
        try:
            v = ler_numero(txt)
        except ValueError:
            messagebox.showerror("Resposta", "Digite um número (pode usar vírgula).")
            return
        if not self.vmin <= v <= self.vmax:
            messagebox.showerror("Resposta", f"A resposta precisa estar entre {fmt(self.vmin)} e {fmt(self.vmax)}.")
            return
        self.valores.append(v)
        self.ent_valor.delete(0, tk.END)
        self.redesenhar()

    def desfazer(self):
        if self.valores:
            self.valores.pop()
            self.redesenhar()

    def limpar(self):
        if self.valores and messagebox.askyesno("Limpar", "Deseja apagar todos os dados da pesquisa?"):
            self.valores = []
            self.fulcro = (self.vmin + self.vmax) / 2
            self.redesenhar()

    def e_se(self):
        if len(self.valores) < 2:
            messagebox.showinfo("E se?", "Colete pelo menos duas respostas antes.")
            return
        antes_media, antes_med = media(self.valores), mediana(self.valores)
        extremo = self.vmax
        self.valores.append(extremo)
        depois_media, depois_med = media(self.valores), mediana(self.valores)
        self.redesenhar()
        messagebox.showinfo(
            "E se?",
            f"Entrou uma resposta extrema: {fmt(extremo)} {self.unidade.get()}.\n\n"
            f"Média: {fmt(antes_media)} → {fmt(depois_media)}\n"
            f"Mediana: {fmt(antes_med)} → {fmt(depois_med)}\n\n"
            "Por que a média se deslocou mais que a mediana?\n"
            "(Use \"Desfazer última\" para tirar o valor extremo.)")

    # ======================= APOIO (FULCRO) =======================
    def px(self, v):
        return self.ESQ + (v - self.vmin) / (self.vmax - self.vmin) * (self.DIR - self.ESQ)

    def valor_do_px(self, x):
        v = self.vmin + (x - self.ESQ) / (self.DIR - self.ESQ) * (self.vmax - self.vmin)
        return min(max(v, self.vmin), self.vmax)

    def clicar(self, ev):
        fx = self.px(self.fulcro)
        if abs(ev.x - fx) <= 22 and self.BASE_Y - 10 <= ev.y <= self.BASE_Y + 45:
            self.arrastando = True

    def arrastar(self, ev):
        if not self.arrastando:
            return
        v = self.valor_do_px(ev.x)
        if self.valores:  # "imã": perto da média, o apoio encaixa no ponto de equilíbrio
            m = media(self.valores)
            if abs(v - m) < (self.vmax - self.vmin) * 0.012:
                v = m
        self.fulcro = v
        self.redesenhar()

    def soltar(self, ev):
        self.arrastando = False

    def equilibrar(self):
        if not self.valores or self.animando:
            return
        self.animando = True
        alvo = media(self.valores)

        def passo():
            dif = alvo - self.fulcro
            if abs(dif) < (self.vmax - self.vmin) * 0.003:
                self.fulcro = alvo
                self.animando = False
            else:
                self.fulcro += dif * 0.12
                self.root.after(30, passo)
            self.redesenhar()

        passo()

    def equilibrada(self):
        return bool(self.valores) and abs(self.fulcro - media(self.valores)) < 1e-9

    # ======================= DESENHO =======================
    def passo_marcas(self):
        r = self.vmax - self.vmin
        for p in (0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000):
            if r / p <= 12:
                return p
        return r / 10

    def redesenhar(self):
        cv = self.cv
        cv.delete("all")
        vals = self.valores
        n = len(vals)
        fx = self.px(self.fulcro)

        # inclinação da reta: o lado com mais "distância" desce
        if n == 0 or self.equilibrada():
            ang = 0.0
        else:
            torque = sum(v - self.fulcro for v in vals) / (n * (self.vmax - self.vmin))
            ang = max(-0.12, min(0.12, torque * 1.2))
        tg = math.tan(ang)

        def y_reta(x):
            return self.BASE_Y + (x - fx) * tg

        # chão
        cv.create_line(20, self.BASE_Y + 38, self.W - 20, self.BASE_Y + 38, fill="#bbb", width=2)

        # reta (régua)
        x0, x1 = self.ESQ - 25, self.DIR + 25
        cv.create_line(x0, y_reta(x0), x1, y_reta(x1), width=6, fill=COR_REGUA, capstyle=tk.ROUND)
        p = self.passo_marcas()
        v = math.ceil(self.vmin / p) * p
        while v <= self.vmax + 1e-9:
            x = self.px(v)
            cv.create_line(x, y_reta(x) + 3, x, y_reta(x) + 10, width=2)
            cv.create_text(x, y_reta(x) + 20, text=fmt(v), font=("Arial", 9))
            v += p

        # apoio (triângulo arrastável), desenhado por cima das marcas
        cv.create_polygon(fx, self.BASE_Y + 4, fx - 16, self.BASE_Y + 38, fx + 16, self.BASE_Y + 38,
                          fill=COR_FULCRO, outline="black")
        cv.create_text(fx, self.BASE_Y + 52, text=f"apoio: {fmt(round(self.fulcro, 2))}",
                       fill=COR_FULCRO, font=("Arial", 10, "bold"))

        # bolinhas empilhadas
        lista_modas = modas(vals) if n else []
        cont = Counter(round(v, 6) for v in vals)
        for chave, freq in cont.items():
            x = self.px(chave)
            for i in range(freq):
                cy = y_reta(x) - self.R - 4 - i * (2 * self.R + 1)
                cor = COR_MODA if (self.ver_moda.get() and chave in lista_modas) else COR_BOLA
                cv.create_oval(x - self.R, cy - self.R, x + self.R, cy + self.R, fill=cor, outline="black")

        # média
        if n and self.ver_media.get():
            m = media(vals)
            xm = self.px(m)
            cv.create_line(xm, 70, xm, self.BASE_Y + 38, fill=COR_OK, dash=(5, 3), width=2)
            cv.create_text(xm, 62, text=f"média = {fmt(round(m, 2))}", fill=COR_OK, font=("Arial", 11, "bold"))

        # amplitude
        if n and self.ver_amplitude.get():
            a, b = min(vals), max(vals)
            ya = 30
            cv.create_line(self.px(a), ya, self.px(b), ya, arrow=tk.BOTH, width=2, fill="#8A2BE2")
            cv.create_text((self.px(a) + self.px(b)) / 2, ya - 12,
                           text=f"amplitude = {fmt(b)} − {fmt(a)} = {fmt(round(b - a, 2))}",
                           fill="#8A2BE2", font=("Arial", 11, "bold"))

        # mediana: fila ordenada
        if n and self.ver_mediana.get():
            s = sorted(vals)
            larg = min(40, (self.W - 40) / n)
            xi = (self.W - larg * n) / 2
            y = self.H - 50
            meio = [n // 2] if n % 2 else [n // 2 - 1, n // 2]
            for i, v in enumerate(s):
                cor = "#FFD700" if i in meio else "white"
                cv.create_rectangle(xi + i * larg, y, xi + (i + 1) * larg, y + 26, fill=cor, outline="#555")
                if larg >= 18:
                    cv.create_text(xi + (i + 0.5) * larg, y + 13, text=fmt(v), font=("Arial", 9))
            cv.create_text(self.W / 2, y - 12, text=f"Fila em ordem → mediana = {fmt(round(mediana(vals), 2))}",
                           font=("Arial", 11, "bold"))

        self.atualizar_textos()

    def atualizar_textos(self):
        vals = self.valores
        n = len(vals)
        u = self.unidade.get()
        if n == 0:
            self.lbl_equilibrio.config(text="Digite as respostas da turma para começar.", fg="black")
            self.lbl_medidas.config(text="")
            return

        f = self.fulcro
        esq = sum(f - v for v in vals if v < f)
        dir_ = sum(v - f for v in vals if v > f)
        if self.equilibrada():
            self.lbl_equilibrio.config(
                text=f"EQUILIBRADA! Distâncias à esquerda = {fmt(round(esq, 2))} e à direita = {fmt(round(dir_, 2))}. "
                     f"O apoio está na média.", fg=COR_OK)
        else:
            lado = "direita" if dir_ > esq else "esquerda"
            self.lbl_equilibrio.config(
                text=f"Apoio em {fmt(round(f, 2))}: distâncias à esquerda = {fmt(round(esq, 2))} | "
                     f"à direita = {fmt(round(dir_, 2))} → a reta tomba para a {lado}.", fg="black")

        partes = [f"Respostas: {n}"]
        if self.ver_moda.get():
            lm = modas(vals)
            partes.append("Moda: não há (todos com a mesma frequência)" if not lm
                          else "Moda: " + " e ".join(fmt(m) for m in lm) + f" {u}")
        if self.ver_media.get():
            partes.append(f"Média: {fmt(round(sum(vals), 2))} ÷ {n} = {fmt(round(media(vals), 2))} {u}")
        if self.ver_mediana.get():
            partes.append(f"Mediana: {fmt(round(mediana(vals), 2))} {u}")
        if self.ver_amplitude.get():
            partes.append(f"Amplitude: {fmt(round(max(vals) - min(vals), 2))} {u}")
        self.lbl_medidas.config(text="   |   ".join(partes))

    # ======================= CLASSES =======================
    def montar_classes(self):
        if not self.valores:
            messagebox.showinfo("Classes", "Colete as respostas antes.")
            return
        try:
            h = ler_numero(self.ent_faixa.get())
        except ValueError:
            messagebox.showerror("Classes", "O tamanho da faixa precisa ser um número.")
            return
        if h <= 0:
            messagebox.showerror("Classes", "O tamanho da faixa precisa ser maior que zero.")
            return

        k = max(1, math.ceil((self.vmax - self.vmin) / h - 1e-9))
        grupos = [[] for _ in range(k)]
        for v in self.valores:
            i = min(int((v - self.vmin) // h), k - 1)  # o máximo entra na última classe
            grupos[i].append(v)

        jan = tk.Toplevel(self.root)
        jan.title("Tabela de frequência por classes")
        jan.configure(bg="white")
        tk.Label(jan, text=self.pergunta.get(), font=("Arial", 12, "bold"), bg="white").grid(
            row=0, column=0, columnspan=3, pady=6)
        for c, cab in enumerate(("Classe", "Frequência", "Respostas que entraram")):
            tk.Label(jan, text=cab, font=("Arial", 11, "bold"), bg="#ddd", padx=8, relief="ridge").grid(
                row=1, column=c, sticky="nsew")
        for i, g in enumerate(grupos):
            a = self.vmin + i * h
            b = min(self.vmin + (i + 1) * h, self.vmax)
            fecha = "⊢|" if i == k - 1 else "⊢"
            tk.Label(jan, text=f"{fmt(round(a, 2))} {fecha} {fmt(round(b, 2))}", bg="white", padx=8,
                     relief="ridge").grid(row=i + 2, column=0, sticky="nsew")
            tk.Label(jan, text=str(len(g)), bg="white", relief="ridge").grid(row=i + 2, column=1, sticky="nsew")
            tk.Label(jan, text=", ".join(fmt(v) for v in sorted(g)) or "-", bg="white", padx=8, anchor="w",
                     relief="ridge").grid(row=i + 2, column=2, sticky="nsew")
        tk.Label(jan, text=f"Total: {len(self.valores)}", font=("Arial", 11, "bold"), bg="white").grid(
            row=k + 2, column=1)
        tk.Label(jan, text="a ⊢ b: inclui a e não inclui b (a última classe inclui o máximo).",
                 bg="white", fg="#555").grid(row=k + 3, column=0, columnspan=3)

        # histograma
        hw, hh = 520, 260
        hc = tk.Canvas(jan, width=hw, height=hh, bg="white")
        hc.grid(row=k + 4, column=0, columnspan=3, pady=8)
        maior = max(len(g) for g in grupos) or 1
        larg = (hw - 60) / k
        for i, g in enumerate(grupos):
            x0 = 40 + i * larg
            alt = len(g) / maior * (hh - 70)
            hc.create_rectangle(x0, hh - 30 - alt, x0 + larg, hh - 30, fill=COR_BOLA, outline="black")
            hc.create_text(x0 + larg / 2, hh - 38 - alt, text=str(len(g)), font=("Arial", 10, "bold"))
            hc.create_text(x0, hh - 18, text=fmt(round(self.vmin + i * h, 2)), font=("Arial", 9))
        hc.create_text(40 + k * larg, hh - 18, text=fmt(self.vmax), font=("Arial", 9))
        hc.create_line(40, hh - 30, 40 + k * larg, hh - 30, width=2)

    # ======================= SALVAR =======================
    def salvar_csv(self):
        if not self.valores:
            messagebox.showinfo("Salvar", "Não há dados para salvar.")
            return
        caminho = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("Planilha CSV", "*.csv")],
                                               initialfile="pesquisa_turma.csv")
        if not caminho:
            return
        with open(caminho, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow([self.titulo.get()])
            w.writerow([self.pergunta.get()])
            w.writerow(["resposta", f"valor ({self.unidade.get()})"])
            for i, v in enumerate(self.valores, 1):
                w.writerow([i, fmt(v)])
        messagebox.showinfo("Salvar", "Dados salvos.")


if __name__ == "__main__":
    root = tk.Tk()
    app = GeoCensoGeral(root)
    root.mainloop()
