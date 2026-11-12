
# Trabalho 03 - Controle de Gastos Pessoais
import json
import os
import math
from datetime import datetime

ARQUIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'movimentacoes.json')


def salvar_dados(movimentacoes):
    # Salva todas as movimentações no arquivo JSON.
    try:
        with open(ARQUIVO, 'w', encoding='utf-8') as arquivo:
            json.dump(movimentacoes, arquivo, indent=4, ensure_ascii=False)
        return True

    except OSError:
        print('Erro ao salvar os dados.')
        return False


def carregar_dados():
    # Carrega os dados salvos quando o programa é iniciado.
    try:
        with open(ARQUIVO, 'r', encoding='utf-8') as arquivo:
            conteudo = arquivo.read()

        # Se o arquivo estiver vazio, começa com uma lista vazia.
        if conteudo.strip() == '':
            salvar_dados([])
            return []

        movimentacoes = json.loads(conteudo)

        if not isinstance(movimentacoes, list):
            raise ValueError

        # Confere se os dados salvos estão corretos.
        ids = []

        for item in movimentacoes:
            if not isinstance(item, dict):
                raise ValueError

            identificador = item['id']
            descricao = item['descricao']
            valor = item['valor']
            tipo = item['tipo']
            data = item['data']

            if type(identificador) != int or identificador <= 0 or identificador in ids:
                raise ValueError

            if not isinstance(descricao, str) or descricao.strip() == '':
                raise ValueError

            if type(valor) not in (int, float) or not math.isfinite(valor) or valor <= 0:
                raise ValueError

            if tipo not in ('Receita', 'Despesa'):
                raise ValueError

            datetime.strptime(data, '%d/%m/%Y %H:%M')

            ids.append(identificador)

        return movimentacoes

    except FileNotFoundError:
        # Se o arquivo não existir, cria um novo.
        salvar_dados([])
        return []

    except (ValueError, KeyError, TypeError, OverflowError):
        print('Erro: arquivo JSON inválido.')
        return None

    except OSError:
        print('Não foi possível abrir o arquivo.')
        return None


def dinheiro(valor):
    # Converte o valor para o formato de dinheiro brasileiro.
    texto = f'{valor:,.2f}'
    return 'R$ ' + texto.replace(',', 'X').replace('.', ',').replace('X', '.')


def menu():
    print('\nMENU')
    print('1 - Adicionar Receita')
    print('2 - Adicionar Despesa')
    print('3 - Listar Movimentações')
    print('4 - Consultar Saldo')
    print('5 - Excluir Movimentação')
    print('6 - Gerar Relatório')
    print('0 - Sair')


def adicionar_movimentacao(movimentacoes, tipo):

    # O while repete até o usuário informar uma descrição válida.
    # Usamos while porque não sabemos quantas tentativas serão necessárias.
    while True:
        descricao = input('Descrição: ').strip()

        if descricao != '':
            break  # Sai do while quando a descrição não está vazia.

        print('A descrição não pode ficar vazia.')

    # Continua pedindo o valor até receber um número válido.
    while True:
        try:
            valor = float(input('Valor: ').replace(',', '.'))

            if not math.isfinite(valor) or valor <= 0:
                print('Informe um valor positivo.')
                continue  # Volta ao início do while para pedir outro valor.

            valor = round(valor, 2)

            if valor <= 0:
                print('O valor mínimo é R$ 0,01.')
                continue

            break  # Sai do while quando o valor estiver correto.

        except ValueError:
            print('Valor inválido. Digite um número.')

    # Permite informar uma data ou utilizar a data atual.
    while True:
        data = input('Data e hora (DD/MM/AAAA HH:MM) ou Enter para agora: ').strip()

        if data == '':
            data = datetime.now().strftime('%d/%m/%Y %H:%M')
            break

        try:
            data = datetime.strptime(data, '%d/%m/%Y %H:%M')
            data = data.strftime('%d/%m/%Y %H:%M')
            break

        except ValueError:
            print('Data inválida. Exemplo: 11/11/2026 19:30.')

    # Procura o maior ID para evitar números repetidos após exclusões.
    maior_id = 0

    for item in movimentacoes:
        if item['id'] > maior_id:
            maior_id = item['id']

    nova = {
        'id': maior_id + 1,
        'descricao': descricao,
        'valor': valor,
        'tipo': tipo,
        'data': data
    }

    movimentacoes.append(nova)

    if salvar_dados(movimentacoes):
        print(f'{tipo} cadastrada com sucesso!')
    else:
        movimentacoes.pop()


def listar_movimentacoes(movimentacoes):

    if len(movimentacoes) == 0:
        print('Nenhuma movimentação cadastrada.')
        return  # Encerra a função se não houver movimentações.

    # O for percorre cada movimentação da lista, uma por vez.
    # Usamos for porque queremos passar por todos os itens existentes.
    for item in movimentacoes:
        print(f"{item['id']} - {item['data']} | {item['tipo']} | "
              f"{dinheiro(item['valor'])} | {item['descricao']}")


def calcular_totais(movimentacoes):
    receitas = 0
    despesas = 0

    # Percorre a lista e separa os valores de receitas e despesas.
    for item in movimentacoes:
        centavos = round(item['valor'] * 100)

        if item['tipo'] == 'Receita':
            receitas += centavos
        else:
            despesas += centavos

    saldo = receitas - despesas

    return receitas / 100, despesas / 100, saldo / 100


def consultar_saldo(movimentacoes):
    receitas, despesas, saldo = calcular_totais(movimentacoes)

    print(f'Saldo atual: {dinheiro(saldo)}')


def excluir_movimentacao(movimentacoes):

    if len(movimentacoes) == 0:
        print('Nenhuma movimentação para excluir.')
        return

    listar_movimentacoes(movimentacoes)

    try:
        identificador = int(input('Digite o ID da movimentação que deseja excluir: '))

    except ValueError:
        print('ID inválido. Digite um número inteiro.')
        return

    # Procura a movimentação que possui o ID informado.
    for item in movimentacoes:
        if item['id'] == identificador:
            posicao = movimentacoes.index(item)
            movimentacoes.remove(item)

            if salvar_dados(movimentacoes):
                print('Movimentação excluída com sucesso!')
            else:
                movimentacoes.insert(posicao, item)

            return  # Encerra a função após encontrar o ID.

    print('Movimentação não encontrada.')


def gerar_relatorio(movimentacoes):
    receitas, despesas, saldo = calcular_totais(movimentacoes)

    print('\nRELATÓRIO FINANCEIRO')
    print(f'Total de Receitas: {dinheiro(receitas)}')
    print(f'Total de Despesas: {dinheiro(despesas)}')
    print(f'Saldo Atual: {dinheiro(saldo)}')
    print(f'Quantidade de Movimentações: {len(movimentacoes)}')


def iniciar():
    movimentacoes = carregar_dados()

    if movimentacoes is None:
        return

    print('Bem-vindo ao Controle de Gastos Pessoais!')

    # O while mantém o menu funcionando até o usuário escolher sair.
    # O break encerra o laço quando a opção 0 ou 7 é escolhida.
    while True:
        menu()
        escolha = input('Escolha uma opção: ').strip()

        if escolha == '1':
            adicionar_movimentacao(movimentacoes, 'Receita')

        elif escolha == '2':
            adicionar_movimentacao(movimentacoes, 'Despesa')

        elif escolha == '3':
            listar_movimentacoes(movimentacoes)

        elif escolha == '4':
            consultar_saldo(movimentacoes)

        elif escolha == '5':
            excluir_movimentacao(movimentacoes)

        elif escolha == '6':
            gerar_relatorio(movimentacoes)

        elif escolha == '0':
            print('Obrigado por utilizar o Controle de Gastos Pessoais!')
            break

        else:
            print('Opção inválida. Digite novamente.')


if __name__ == '__main__':
    iniciar()
