import json
import os
from datetime import datetime

# Nomes dos arquivos JSON para persistência dos dados
ARQUIVO_PRODUTOS = "produtos.json"
ARQUIVO_MOVIMENTACOES = "movimentacoes.json"

def carregar_dados(nome_arquivo):
    """
    Carrega os dados de um arquivo JSON. 
    Trata exceções de arquivo inexistente ou corrompido, retornando uma lista vazia.
    """
    try:
        if not os.path.exists(nome_arquivo):
            return []
        with open(nome_arquivo, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"[Aviso] Erro ao ler o arquivo {nome_arquivo}: {e}. Iniciando com lista vazia.")
        return []
    except Exception as e:
        print(f"[Erro Inesperado] Falha ao carregar {nome_arquivo}: {e}")
        return []

def salvar_dados(nome_arquivo, dados):
    """
    Salva os dados em um arquivo JSON com tratamento de exceções.
    """
    try:
        with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"[Erro] Falha ao salvar os dados no arquivo {nome_arquivo}: {e}")

class SistemaEstoque:
    def __init__(self):
        # Carrega os dados persistidos ao iniciar o sistema
        self.produtos = carregar_dados(ARQUIVO_PRODUTOS)
        self.movimentacoes = carregar_dados(ARQUIVO_MOVIMENTACOES)

    def salvar_tudo(self):
        """Salva produtos e movimentações nos respectivos arquivos JSON."""
        salvar_dados(ARQUIVO_PRODUTOS, self.produtos)
        salvar_dados(ARQUIVO_MOVIMENTACOES, self.movimentacoes)

    def codigo_existe(self, codigo):
        """Verifica se já existe um produto cadastrado com o código informado."""
        return any(p["codigo"] == codigo for p in self.produtos)

    def incluir_produto(self):
        print("\n--- INCLUIR NOVO PRODUTO ---")
        try:
            codigo = int(input("Digite o código (inteiro): "))
            if self.codigo_existe(codigo):
                print("[Erro] Já existe um produto cadastrado com este código!")
                return

            descricao = input("Digite o nome/descrição do produto: ").strip()
            if not descricao:
                print("[Erro] O nome do produto é obrigatório!")
                return

            quantidade = int(input("Digite a quantidade inicial: "))
            if quantidade < 0:
                print("[Erro] A quantidade não pode ser negativa!")
                return

            estoque_minimo = int(input("Digite o estoque mínimo: "))
            if estoque_minimo < 0:
                print("[Erro] O estoque mínimo não pode ser negativo!")
                return

            preco = float(input("Digite o preço unitário (R$): "))
            if preco <= 0:
                print("[Erro] O preço unitário deve ser maior que zero!")
                return

            novo_produto = {
                "codigo": codigo,
                "descricao": descricao,
                "quantidade": quantidade,
                "estoque_minimo": estoque_minimo,
                "preco": preco
            }

            self.produtos.append(novo_produto)
            self.salvar_tudo()
            print("[Sucesso] Produto cadastrado com sucesso!")

        except ValueError:
            print("[Erro] Dados inválidos! Insira números inteiros ou decimais onde exigido.")

    def alterar_produto(self):
        print("\n--- ALTERAR PRODUTO ---")
        try:
            codigo = int(input("Digite o código do produto que deseja alterar: "))
            produto = next((p for p in self.produtos if p["codigo"] == codigo), None)

            if not produto:
                print("[Erro] Produto não encontrado.")
                return

            print(f"Atual -> Descrição: {produto['descricao']} | Qtd: {produto['quantidade']} | Mín: {produto['estoque_minimo']} | Preço: R$ {produto['preco']:.2f}")
            print("Pressione Enter sem digitar nada para manter o valor atual.")

            nova_desc = input(f"Nova descrição [{produto['descricao']}]: ").strip()
            if nova_desc:
                produto["descricao"] = nova_desc

            nova_qtd_str = input(f"Nova quantidade [{produto['quantidade']}]: ").strip()
            if nova_qtd_str:
                nova_qtd = int(nova_qtd_str)
                if nova_qtd < 0:
                    print("[Erro] A quantidade não pode ser negativa. Alteração cancelada.")
                    return
                produto["quantidade"] = nova_qtd

            novo_min_str = input(f"Novo estoque mínimo [{produto['estoque_minimo']}]: ").strip()
            if novo_min_str:
                novo_min = int(novo_min_str)
                if novo_min < 0:
                    print("[Erro] O estoque mínimo não pode ser negativo. Alteração cancelada.")
                    return
                produto["estoque_minimo"] = novo_min

            novo_preco_str = input(f"Novo preço [{produto['preco']}]: ").strip()
            if novo_preco_str:
                novo_preco = float(novo_preco_str)
                if novo_preco <= 0:
                    print("[Erro] O preço deve ser maior que zero. Alteração cancelada.")
                    return
                produto["preco"] = novo_preco

            self.salvar_tudo()
            print("[Sucesso] Produto alterado com sucesso!")

        except ValueError:
            print("[Erro] Entrada inválida! Certifique-se de digitar números válidos.")

    def excluir_produto(self):
        print("\n--- EXCLUIR PRODUTO ---")
        try:
            codigo = int(input("Digite o código do produto a ser excluído: "))
            produto = next((p for p in self.produtos if p["codigo"] == codigo), None)

            if not produto:
                print("[Erro] Produto não encontrado.")
                return

            confirmacao = input(f"Tem certeza que deseja excluir '{produto['descricao']}'? (s/n): ").strip().lower()
            if confirmacao == 's':
                self.produtos = [p for p in self.produtos if p["codigo"] != codigo]
                self.salvar_tudo()
                print("[Sucesso] Produto excluído com sucesso!")
            else:
                print("Operação cancelada.")

        except ValueError:
            print("[Erro] Código inválido.")

    def listar_produtos(self):
        print("\n--- LISTA DE PRODUTOS ---")
        if not self.produtos:
            print("Nenhum produto cadastrado.")
            return

        print(f"{'Código':<8} | {'Descrição':<25} | {'Qtd':<8} | {'Mín':<6} | {'Preço (R$)':<10}")
        print("-" * 65)
        for p in self.produtos:
            print(f"{p['codigo']:<8} | {p['descricao']:<25} | {p['quantidade']:<8} | {p['estoque_minimo']:<6} | {p['preco']:<10.2f}")

    def registrar_entrada(self):
        print("\n--- REGISTRAR ENTRADA DE MERCADORIA ---")
        try:
            codigo = int(input("Digite o código do produto: "))
            produto = next((p for p in self.produtos if p["codigo"] == codigo), None)

            if not produto:
                print("[Erro] Produto não encontrado.")
                return

            qtd_entrada = int(input("Digite a quantidade de entrada: "))
            if qtd_entrada <= 0:
                print("[Erro] A quantidade de entrada deve ser maior que zero.")
                return

            data = input("Digite a data (DD/MM/AAAA) [Deixe em branco para usar a data atual]: ").strip()
            if not data:
                data = datetime.now().strftime("%d/%m/%Y")

            produto["quantidade"] += qtd_entrada

            movimentacao = {
                "tipo": "ENTRADA",
                "codigo_produto": codigo,
                "descricao_produto": produto["descricao"],
                "quantidade": qtd_entrada,
                "data": data
            }
            self.movimentacoes.append(movimentacao)
            self.salvar_tudo()
            print(f"[Sucesso] Entrada registrada! Novo estoque de '{produto['descricao']}': {produto['quantidade']}")

        except ValueError:
            print("[Erro] Entrada inválida. Digite valores numéricos inteiros.")

    def registrar_saida(self):
        print("\n--- REGISTRAR SAÍDA DE MERCADORIA ---")
        try:
            codigo = int(input("Digite o código do produto: "))
            produto = next((p for p in self.produtos if p["codigo"] == codigo), None)

            if not produto:
                print("[Erro] Produto não encontrado.")
                return

            qtd_saida = int(input("Digite a quantidade de saída: "))
            if qtd_saida <= 0:
                print("[Erro] A quantidade de saída deve ser maior que zero.")
                return

            if qtd_saida > produto["quantidade"]:
                print(f"[Erro] Estoque insuficiente! Estoque atual: {produto['quantidade']}. Saída solicitada: {qtd_saida}.")
                return

            data = input("Digite a data (DD/MM/AAAA) [Deixe em branco para usar a data atual]: ").strip()
            if not data:
                data = datetime.now().strftime("%d/%m/%Y")

            produto["quantidade"] -= qtd_saida

            movimentacao = {
                "tipo": "SAIDA",
                "codigo_produto": codigo,
                "descricao_produto": produto["descricao"],
                "quantidade": qtd_saida,
                "data": data
            }
            self.movimentacoes.append(movimentacao)
            self.salvar_tudo()
            print(f"[Sucesso] Saída registrada! Novo estoque de '{produto['descricao']}': {produto['quantidade']}")

        except ValueError:
            print("[Erro] Entrada inválida. Digite valores numéricos inteiros.")

    def consultar_estoque(self):
        print("\n--- CONSULTAR ESTOQUE ---")
        print("1. Consultar por Código")
        print("2. Consultar por Nome")
        print("3. Listar Todos")
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            try:
                codigo = int(input("Digite o código: "))
                produto = next((p for p in self.produtos if p["codigo"] == codigo), None)
                if produto:
                    print(f"\nCódigo: {produto['codigo']} | Nome: {produto['descricao']} | Quantidade: {produto['quantidade']} | Mínimo: {produto['estoque_minimo']} | Preço: R$ {produto['preco']:.2f}")
                else:
                    print("[Aviso] Produto não encontrado.")
            except ValueError:
                print("[Erro] Código inválido.")
        elif opcao == "2":
            termo = input("Digite o nome ou parte do nome: ").strip().lower()
            encontrados = [p for p in self.produtos if termo in p["descricao"].lower()]
            if encontrados:
                print(f"\n{'Código':<8} | {'Descrição':<25} | {'Qtd':<8} | {'Mín':<6} | {'Preço (R$)':<10}")
                print("-" * 65)
                for p in encontrados:
                    print(f"{p['codigo']:<8} | {p['descricao']:<25} | {p['quantidade']:<8} | {p['estoque_minimo']:<6} | {p['preco']:<10.2f}")
            else:
                print("[Aviso] Nenhum produto encontrado com este termo.")
        elif opcao == "3":
            self.listar_produtos()
        else:
            print("[Erro] Opção inválida.")

    def consultar_estoque_baixo(self):
        print("\n--- PRODUTOS COM ESTOQUE BAIXO (Qtd <= Mínimo) ---")
        baixos = [p for p in self.produtos if p["quantidade"] <= p["estoque_minimo"]]

        if not baixos:
            print("Nenhum produto com estoque baixo no momento.")
            return

        print(f"{'Produto':<25} | {'Quantidade':<10} | {'Mínimo':<8}")
        print("-" * 50)
        for p in baixos:
            print(f"{p['descricao']:<25} | {p['quantidade']:<10} | {p['estoque_minimo']:<8}")

    def menu(self):
        while True:
            print("\n========================================")
            print("    SISTEMA DE CONTROLE DE ESTOQUE")
            print("========================================")
            print("1. Gerenciar Produtos (Incluir/Alterar/Excluir/Listar)")
            print("2. Registrar Entrada de Mercadoria")
            print("3. Registrar Saída de Mercadoria")
            print("4. Consultar Estoque")
            print("5. Consultar Produtos com Estoque Baixo")
            print("0. Sair")

            opcao = input("Escolha uma opção: ").strip()

            if opcao == "1":
                print("\n--- GERENCIAMENTO DE PRODUTOS ---")
                print("1. Incluir Produto")
                print("2. Alterar Produto")
                print("3. Excluir Produto")
                print("4. Listar Produtos")
                sub = input("Escolha: ").strip()
                if sub == "1":
                    self.incluir_produto()
                elif sub == "2":
                    self.alterar_produto()
                elif sub == "3":
                    self.excluir_produto()
                elif sub == "4":
                    self.listar_produtos()
                else:
                    print("[Erro] Opção inválida.")
            elif opcao == "2":
                self.registrar_entrada()
            elif opcao == "3":
                self.registrar_saida()
            elif opcao == "4":
                self.consultar_estoque()
            elif opcao == "5":
                self.consultar_estoque_baixo()
            elif opcao == "0":
                print("Encerrando o sistema. Até logo!")
                break
            else:
                print("[Erro] Opção inválida. Tente novamente.")

if __name__ == "__main__":
    sistema = SistemaEstoque()
    sistema.menu()