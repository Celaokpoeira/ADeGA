import json
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import messagebox

# --- 1. Classes de Dados (Manutenção da Estrutura) ---


class Bebida:
    """Representa uma bebida na adega."""

    def __init__(self, nome, valor_compra, valor_venda, quantidade_estoque=0, vendidas=0):
        self.nome = nome
        self.valor_compra = valor_compra
        self.valor_venda = valor_venda
        self.quantidade_estoque = quantidade_estoque
        self.vendidas = vendidas

    def to_dict(self):
        return {
            'nome': self.nome,
            'valor_compra': self.valor_compra,
            'valor_venda': self.valor_venda,
            'quantidade_estoque': self.quantidade_estoque,
            'vendidas': self.vendidas
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data['nome'],
            data['valor_compra'],
            data['valor_venda'],
            data['quantidade_estoque'],
            data['vendidas']
        )


class Adega:
    """Gerencia o estoque de bebidas e as transações financeiras."""

    def __init__(self, nome_arquivo='adega_data.json'):
        self.nome_arquivo = nome_arquivo
        self.estoque = {}
        self.vendas_historico = []
        self.carregar_dados()

    def salvar_dados(self):
        data = {
            'estoque': {nome: bebida.to_dict() for nome, bebida in self.estoque.items()},
            'vendas_historico': self.vendas_historico
        }
        with open(self.nome_arquivo, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)

    def carregar_dados(self):
        try:
            with open(self.nome_arquivo, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.estoque = {
                    nome: Bebida.from_dict(dado)
                    for nome, dado in data.get('estoque', {}).items()
                }
                self.vendas_historico = data.get('vendas_historico', [])
        except (FileNotFoundError, json.JSONDecodeError):
            pass  # Inicia com dados vazios se o arquivo não existir ou estiver corrompido

    # Métodos de Estoque/Venda (Reduzidos para a GUI)
    def adicionar_bebida(self, nome, valor_compra, valor_venda, quantidade):
        # Lógica de adicionar
        if nome in self.estoque:
            self.estoque[nome].quantidade_estoque += quantidade
        else:
            self.estoque[nome] = Bebida(
                nome, valor_compra, valor_venda, quantidade)
        self.salvar_dados()
        return f"Estoque de '{nome}' atualizado. Total: {self.estoque[nome].quantidade_estoque}."

    def registrar_venda(self, nome, quantidade):
        # Lógica de venda
        if nome not in self.estoque:
            return "ERRO: Bebida não encontrada."

        bebida = self.estoque[nome]
        if quantidade > bebida.quantidade_estoque:
            return f"ERRO: Estoque insuficiente. Disponível: {bebida.quantidade_estoque}."

        bebida.quantidade_estoque -= quantidade
        bebida.vendidas += quantidade
        valor_total = quantidade * bebida.valor_venda
        custo_total = quantidade * bebida.valor_compra
        lucro = valor_total - custo_total

        self.vendas_historico.append({
            'data': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'nome_bebida': nome,
            'quantidade': quantidade,
            'valor_venda_unitario': bebida.valor_venda,
            'valor_compra_unitario': bebida.valor_compra,
            'valor_total_venda': valor_total,
            'custo_total': custo_total,
            'lucro': lucro
        })

        self.salvar_dados()
        return f"Venda de {quantidade}x '{nome}' registrada. Lucro: R${lucro:.2f}"

    def get_estoque_data(self):
        """Retorna uma lista de dados de estoque para exibição."""
        data = []
        for b in self.estoque.values():
            data.append(
                f"| {b.nome:<20} | R${b.valor_venda:>6.2f} | {b.quantidade_estoque:>8} | {b.vendidas:>8} |")
        return data


# --- 2. Interface Gráfica (Tkinter) ---

class AdegaApp(tk.Tk):
    def __init__(self, adega):
        super().__init__()
        self.adega = adega
        self.title("Sistema de Gestão de Adega (Visual)")
        self.geometry("800x600")
        # Cor de fundo principal: Azul Marinho Escuro
        self.configure(bg="#001F3F")

        # Configurar estilo de fonte
        fonte_titulo = ('Arial', 16, 'bold')
        fonte_label = ('Arial', 10)

        # Estrutura de Frames
        # Frame de Menu (Azul Escuro)
        self.frame_esquerda = tk.Frame(self, bg="#001F3F", width=250)
        # Frame para o gráfico (Fundo Branco)
        self.frame_grafico = tk.Frame(self, bg="white")

        self.frame_esquerda.pack(side="left", fill="y", padx=10, pady=10)
        self.frame_grafico.pack(side="right", fill="both",
                                expand=True, padx=10, pady=10)

        # Título do Menu
        tk.Label(self.frame_esquerda, text="CONTROLE ADEGA", font=fonte_titulo,
                 fg="#ADD8E6", bg="#001F3F").pack(pady=10)

        # Botões de Ação
        self._criar_botoes(fonte_label)

        # Campo de Mensagens
        self.mensagem_texto = tk.StringVar()
        tk.Label(self.frame_esquerda, textvariable=self.mensagem_texto, fg="yellow", bg="#001F3F",
                 font=('Arial', 9, 'italic'), wraplength=230, justify='left').pack(pady=10)

        # Exibir o gráfico inicial
        self.plotar_analise()

    def _criar_botoes(self, fonte):
        """Cria e empacota os botões principais."""

        botoes_config = [
            ("ADICIONAR ESTOQUE", self.mostrar_janela_adicionar),
            ("REGISTRAR VENDA", self.mostrar_janela_venda),
            ("EXIBIR ESTOQUE", self.mostrar_janela_estoque),
            ("ATUALIZAR GRÁFICO", self.plotar_analise),
            ("SAIR", self.on_closing)
        ]

        for texto, comando in botoes_config:
            tk.Button(self.frame_esquerda, text=texto, command=comando,
                      bg="#1E90FF", fg="white", font=fonte, width=20,
                      activebackground="#4682B4").pack(pady=8)

    def set_mensagem(self, texto):
        self.mensagem_texto.set(
            f"[{datetime.now().strftime('%H:%M')}] {texto}")

    # --- 3. Métodos para Janelas Modais (Entrada de Dados) ---

    def mostrar_janela_adicionar(self):
        """Abre a janela para adicionar estoque."""
        janela = tk.Toplevel(self)
        janela.title("Adicionar Estoque")
        janela.geometry("300x250")
        janela.configure(bg="#F0F8FF")

        # Campos de entrada
        entradas = {}
        campos = ["Nome:", "Custo (R$):", "Venda (R$):", "Quantidade:"]

        for i, campo in enumerate(campos):
            tk.Label(janela, text=campo, bg="#F0F8FF").grid(
                row=i, column=0, padx=5, pady=5, sticky="w")
            entry = tk.Entry(janela, width=25)
            entry.grid(row=i, column=1, padx=5, pady=5)
            # Salvamos as referências dos Entry objects
            entradas[campo.split(' ')[0]] = entry

        # Função de submissão
        def submeter():
            try:
                # 1. Coletar os valores
                # Use .strip() para remover espaços em branco
                nome = entradas["Nome:"].get().strip()

                # 2. Garantir conversão para float/int
                compra = float(entradas["Custo"].get().replace(',', '.'))
                venda = float(entradas["Venda"].get().replace(',', '.'))
                qtd = int(entradas["Quantidade:"].get())

                if not nome:
                    messagebox.showerror(
                        "Erro", "O campo Nome não pode estar vazio.")
                    return
                if compra <= 0 or venda <= 0 or qtd <= 0:
                    messagebox.showerror(
                        "Erro", "Valores (Custo, Venda, Quantidade) devem ser positivos.")
                    return

                # 3. Chamar a lógica de negócio
                msg = self.adega.adicionar_bebida(nome, compra, venda, qtd)
                self.set_mensagem(msg)
                janela.destroy()
            except ValueError:
                # Trata erro se a conversão para float/int falhar
                messagebox.showerror(
                    "Erro", "Valores inválidos. Use números (e ponto/vírgula) para valores e um número inteiro para quantidade.")
            except Exception as e:
                messagebox.showerror("Erro Desconhecido",
                                     f"Ocorreu um erro: {e}")

        tk.Button(janela, text="Salvar", command=submeter, bg="#3CB371", fg="white").grid(
            row=4, column=0, columnspan=2, pady=10)

    def mostrar_janela_venda(self):
        """Abre a janela para registrar venda."""
        janela = tk.Toplevel(self)
        janela.title("Registrar Venda")
        janela.geometry("300x180")
        janela.configure(bg="#F0F8FF")

        # Campos de entrada
        entradas = {}
        campos = ["Nome da Bebida:", "Quantidade Vendida:"]

        for i, campo in enumerate(campos):
            tk.Label(janela, text=campo, bg="#F0F8FF").grid(
                row=i, column=0, padx=5, pady=5, sticky="w")
            entry = tk.Entry(janela, width=25)
            entry.grid(row=i, column=1, padx=5, pady=5)
            # Salvamos as referências dos Entry objects
            entradas[campo.split(' ')[0]] = entry

        # Função de submissão
        def submeter():
            try:
                # 1. Coletar os valores
                # Deve ser "Nome da Bebida" no código real, mas ajustamos o split.
                nome = entradas["Nome"].get().strip()

                # 2. Garantir conversão para int
                qtd = int(entradas["Quantidade"].get())

                if not nome:
                    messagebox.showerror(
                        "Erro", "O campo Nome da Bebida não pode estar vazio.")
                    return
                if qtd <= 0:
                    messagebox.showerror(
                        "Erro", "A quantidade deve ser um número positivo.")
                    return

                # 3. Chamar a lógica de negócio
                msg = self.adega.registrar_venda(nome, qtd)

                if "ERRO" in msg:
                    # Se a lógica de adega retornou um erro (ex: estoque insuficiente)
                    messagebox.showerror("Erro de Venda", msg)
                else:
                    self.set_mensagem(msg)
                    self.plotar_analise()  # Atualiza o gráfico após a venda
                    janela.destroy()

            except ValueError:
                # Trata erro se a conversão para int falhar
                messagebox.showerror(
                    "Erro", "Quantidade inválida. Use um número inteiro positivo.")
            except Exception as e:
                messagebox.showerror("Erro Desconhecido",
                                     f"Ocorreu um erro: {e}")

        tk.Button(janela, text="Registrar", command=submeter, bg="#DC143C", fg="white").grid(
            row=2, column=0, columnspan=2, pady=10)

    def mostrar_janela_estoque(self):
        """Abre uma janela com a lista de estoque."""
        janela = tk.Toplevel(self)
        janela.title("Estoque Atual")
        janela.geometry("400x400")
        janela.configure(bg="#F0F8FF")

        estoque_data = self.adega.get_estoque_data()

        # Cabeçalho da tabela
        header = "| {:<20} | {:<7} | {:<8} | {:<8} |".format(
            "NOME", "PREÇO", "ESTOQUE", "VEND.")
        tk.Label(janela, text=header, font=('Consolas', 10, 'bold'),
                 bg="#F0F8FF").pack(padx=10, pady=(10, 0), anchor='w')
        tk.Label(janela, text="-"*50,
                 bg="#F0F8FF").pack(padx=10, pady=0, anchor='w')

        # Conteúdo da tabela
        for linha in estoque_data:
            tk.Label(janela, text=linha, font=('Consolas', 10),
                     bg="#F0F8FF").pack(padx=10, pady=1, anchor='w')

        if not estoque_data:
            tk.Label(janela, text="O estoque está vazio.",
                     bg="#F0F8FF").pack(padx=10, pady=20)

    # --- 4. Geração e Exibição do Gráfico ---

    def plotar_analise(self):
        """Gera o gráfico de ganhos e projeção e o exibe no frame_grafico."""

        # Limpar o frame anterior
        for widget in self.frame_grafico.winfo_children():
            widget.destroy()

        df_ganhos = self._preparar_dados_financeiros()

        if df_ganhos is None or len(df_ganhos) < 1:
            tk.Label(self.frame_grafico, text="Sem dados de vendas suficientes para análise.",
                     bg="white", fg="red", font=('Arial', 12)).pack(pady=50)
            return

        # 1. Configuração do Gráfico (Matplotlib)
        plt.style.use('dark_background')  # Tema Escuro/Azul para o gráfico
        fig, ax = plt.subplots(figsize=(7, 5), facecolor='#001F3F')

        meses = df_ganhos['mes_ano'].tolist()
        lucros = df_ganhos['lucro'].tolist()

        # Gráfico dos ganhos mensais
        ax.bar(meses, lucros, color='#1E90FF', label='Lucro Mensal')

        if len(df_ganhos) > 1:
            # 2. Projeção
            media_lucros = df_ganhos['lucro'].mean()
            mes_atual = meses[-1]
            lucro_atual = lucros[-1]

            proximo_mes_dt = pd.to_datetime(
                mes_atual) + pd.DateOffset(months=1)
            proximo_mes = proximo_mes_dt.strftime('%Y-%m')

            # Adiciona Média Histórica e Projeção
            ax.axhline(media_lucros, color='yellow', linestyle='--',
                       label=f'Média (R${media_lucros:.2f})')
            ax.bar(proximo_mes, media_lucros, color='#FFA500',
                   alpha=0.6, label='Projeção', hatch='x')

            probabilidade_maior_que_media = 0.50
            if lucro_atual > media_lucros:
                probabilidade_maior_que_media = 0.75
            elif lucro_atual < media_lucros:
                probabilidade_maior_que_media = 0.35

            # Adiciona a Probabilidade como Anotação
            analise_texto = (
                f"Probabilidade > Média no próximo mês: {probabilidade_maior_que_media:.0%}"
            )
            ax.text(0.5, 0.95, analise_texto, transform=ax.transAxes,
                    fontsize=10, color='yellow', ha='center')

        ax.set_title('Ganhos Mensais e Projeção (R$)', color='white')
        ax.set_xlabel('Mês/Ano', color='white')
        ax.set_ylabel('Lucro (R$)', color='white')
        ax.tick_params(axis='x', rotation=45, colors='white')
        ax.tick_params(axis='y', colors='white')
        ax.legend(loc='lower left')
        fig.tight_layout()

        # 3. Integração com Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.frame_grafico)
        canvas_widget = canvas.get_tk_widget()
        canvas_widget.pack(fill=tk.BOTH, expand=True)
        canvas.draw()

        plt.close(fig)  # Fecha a figura Matplotlib para liberar memória

    def _preparar_dados_financeiros(self):
        """Processa o histórico de vendas para análise mensal com Pandas."""
        if not self.adega.vendas_historico:
            return None

        # Processamento idêntico ao código anterior
        df = pd.DataFrame(self.adega.vendas_historico)
        df['data'] = pd.to_datetime(df['data'])
        df['mes_ano'] = df['data'].dt.to_period('M')

        ganhos_mensais = df.groupby('mes_ano')['lucro'].sum().reset_index()
        ganhos_mensais['mes_ano'] = ganhos_mensais['mes_ano'].astype(str)
        return ganhos_mensais

    def on_closing(self):
        """Salva os dados antes de fechar a janela."""
        self.adega.salvar_dados()
        self.destroy()

# --- 5. Execução Principal ---


if __name__ == "__main__":
    # Para testes, podemos simular algumas vendas em meses diferentes.
    # Crie o arquivo adega_data.json com os dados de teste abaixo para ver o gráfico funcionando.

    # Exemplo de dados de teste (Copie e cole isso em 'adega_data.json' na primeira execução para simular)
    """
    {
        "estoque": {
            "Vinho Tinto": {
                "nome": "Vinho Tinto",
                "valor_compra": 20.0,
                "valor_venda": 45.0,
                "quantidade_estoque": 100,
                "vendidas": 150
            }
        },
        "vendas_historico": [
            {
                "data": "2025-09-10 10:00:00",
                "nome_bebida": "Vinho Tinto",
                "quantidade": 50,
                "valor_venda_unitario": 45.0,
                "valor_compra_unitario": 20.0,
                "valor_total_venda": 2250.0,
                "custo_total": 1000.0,
                "lucro": 1250.0
            },
            {
                "data": "2025-10-15 11:30:00",
                "nome_bebida": "Vinho Tinto",
                "quantidade": 100,
                "valor_venda_unitario": 45.0,
                "valor_compra_unitario": 20.0,
                "valor_total_venda": 4500.0,
                "custo_total": 2000.0,
                "lucro": 2500.0
            }
        ]
    }
    """

    adega_manager = Adega()
    app = AdegaApp(adega_manager)
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
