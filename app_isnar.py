import os
import csv
import kaggle
import kagglehub
from datetime import datetime, time

# Paleta de cores da Caixa (exemplo)
CAIXA_COLORS = {
    'azul': '\033[38;2;0;92;169m',
    'laranja': '\033[38;2;243;146;0m',
    'tangerina': '\033[38;2;249;176;0m',
    'ceu': '\033[38;2;0;181;229m',
    'goiaba': '\033[38;2;239;118;94m',
    'turquesa': '\033[38;2;84;187;171m',
    'uva': '\033[38;2;178;111;155m',
    'limao': '\033[38;2;175;202;11m',
    'azul_marinho': '\033[38;2;0;65;152m',
    'branco': '\033[38;2;255;255;255m',
    'reset': '\033[0m'
}

def print_caixa(text, color='azul'):
    print(f"{CAIXA_COLORS.get(color, '')}{text}{CAIXA_COLORS['reset']}")

def carregar_csv_kaggle():
    try:
        path_olist = kagglehub.dataset_download("carrie1/ecommerce-data")
        print_caixa(f"olist em: {path_olist}", 'azul')
        print_caixa(f"arquivos em {os.listdir(path_olist)}", 'azul')
        arquivo = "data.csv"
        caminho_arquivo = os.path.join(path_olist, arquivo)
        print_caixa(f"caminho_arquivo: {caminho_arquivo}", 'azul')
        dados = []
        # Corrigido para encoding="latin1"
        with open(caminho_arquivo, newline="", encoding="latin1") as f:
            reader = csv.DictReader(f)
            contador_por_invoice = {}
            # Criando a chave única combinando InvoiceNo com o índice
            for linha in reader:
                invoice = linha['InvoiceNo']
                # Inicializa o contador para esse InvoiceNo se ainda não existir
                if invoice not in contador_por_invoice:
                    contador_por_invoice[invoice] = 0
                 # Cria o índice com base no contador atual
                linha['indice'] = f"{invoice}-{contador_por_invoice[invoice]}"
                contador_por_invoice[invoice] += 1
                dados.append(linha)

            # for row in reader:
            #     dados.append(row)
        print_caixa(f"Número de linhas: {len(dados)}", 'verde')
        print_caixa(f"Colunas: {list(dados[0].keys()) if dados else []}", 'verde')
        return dados
    except FileNotFoundError:
        print_caixa('Arquivo não encontrado.', 'amarelo')
        return []
    except Exception as e:
        print_caixa(f'Erro ao carregar CSV: {e}', 'amarelo')
        return []

def indexar_por_id(dados, chave_id):
    index = {}
    for item in dados:
        if chave_id in item:
            if item[chave_id] in index:
                print_caixa(f"Duplicidade de ID: {item[chave_id]}", 'amarelo')
            index[item[chave_id]] = item
    return index

def menu():
    print_caixa("\n--- MENU ONLINE RETAIL ---", 'laranja')
    print_caixa("1. Inserir novo registro (Create)", 'azul')
    print_caixa("2. Buscar por ID (Read)")
    print_caixa("3. Listar todos (Read)")
    print_caixa("4. Atualizar registro (Update)")
    print_caixa("5. Remover registro (Delete)")
    print_caixa("6. Relatórios")
    print_caixa("7. Exportar relatório em CSV")
    print_caixa("0. Sair")
    return input("Escolha uma opção: ")

# Função para inserir novo registro (Create)
def inserir_registro(index, chave_id):
    print_caixa("\n--- Inserir Novo Registro ---", 'azul')
    novo = {}
    for campo in index[next(iter(index))]:
        valor = input(f"{campo}: ")
        novo[campo] = valor
    if novo[chave_id] in index:
        print_caixa("ID já existe!", 'amarelo')
        return
    index[novo[chave_id]] = novo
    print_caixa("Registro inserido com sucesso!", 'verde')

# Função para buscar por ID (Read)
def buscar_por_id(index, chave_id):
    print_caixa("\n--- Buscar por ID ---", 'azul')
    id_busca = input(f"Digite o {chave_id}: ")
    registro = index.get(id_busca)
    if registro:
        print_caixa(str(registro), 'verde')
    else:
        print_caixa("ID não encontrado.", 'amarelo')

# Função para listar todos (Read) com paginação simples
def listar_todos(index, page_size=10):
    print_caixa("\n--- Listar Todos ---", 'azul')
    chaves = list(index.keys())
    total = len(chaves)
    pagina = 0
    while True:
        ini = pagina * page_size
        fim = ini + page_size
        for k in chaves[ini:fim]:
            print(index[k])
        print(f"Página {pagina+1} de {((total-1)//page_size)+1}")
        cmd = input("(N)ext, (P)rev, (S)air: ").lower()
        if cmd == 'n' and fim < total:
            pagina += 1
        elif cmd == 'p' and pagina > 0:
            pagina -= 1
        else:
            break

# Função para atualizar registro (Update)
def atualizar_registro(index, chave_id):
    print_caixa("\n--- Atualizar Registro ---", 'azul')
    id_upd = input(f"Digite o {chave_id} do registro: ")
    registro = index.get(id_upd)
    if not registro:
        print_caixa("ID não encontrado.", 'amarelo')
        return
    for campo in registro:
        novo_valor = input(f"{campo} [{registro[campo]}]: ")
        if novo_valor:
            registro[campo] = novo_valor
    print_caixa("Registro atualizado!", 'verde')

# Função para remover registro (Delete)
def remover_registro(index, chave_id):
    print_caixa("\n--- Remover Registro ---", 'azul')
    id_del = input(f"Digite o {chave_id} do registro: ")
    if id_del in index:
        del index[id_del]
        print_caixa("Registro removido.", 'verde')
    else:
        print_caixa("ID não encontrado.", 'amarelo')

# Função para relatórios
def relatorios(index):
    print_caixa("\n--- Relatórios ---", 'azul')
    print("1. Top N por valor total de vendas")
    print("2. Média de quantidade por país")
    print("3. Filtro: vendas acima de X valor")
    print("0. Voltar")
    op = input("Escolha: ")
    if op == '1':
        try:
            N = int(input("Top quantos? "))
            vendas = [v for v in index.values() if v.get('InvoiceNo') and v.get('Quantity') and v.get('UnitPrice')]
            vendas = [v for v in vendas if v['Quantity'].replace('.', '', 1).replace('-', '', 1).isdigit() and v['UnitPrice'].replace('.', '', 1).replace('-', '', 1).isdigit()]
            vendas = [
                (v['InvoiceNo'], float(v['Quantity']) * float(v['UnitPrice']))
                for v in vendas
            ]
            vendas.sort(key=lambda x: x[1], reverse=True)
            for i, (inv, total) in enumerate(vendas[:N], 1):
                print(f"{i}. InvoiceNo: {inv} | Total: {total:.2f}")
        except Exception as e:
            print_caixa(f"Erro: {e}", 'amarelo')
    elif op == '2':
        # Média de quantidade por país
        paises = {}
        for v in index.values():
            pais = v.get('Country', 'Desconhecido')
            try:
                qtd = float(v.get('Quantity', 0))
            except:
                qtd = 0
            if pais not in paises:
                paises[pais] = []
            paises[pais].append(qtd)
        medias = {p: (sum(q)/len(q) if q else 0) for p, q in paises.items()}
        for p, m in medias.items():
            print(f"{p}: média quantidade = {m:.2f}")
    elif op == '3':
        try:
            valor = float(input("Valor mínimo total da venda: "))
            filtrados = [v for v in index.values() if v.get('Quantity') and v.get('UnitPrice')]
            filtrados = [v for v in filtrados if v['Quantity'].replace('.', '', 1).replace('-', '', 1).isdigit() and v['UnitPrice'].replace('.', '', 1).replace('-', '', 1).isdigit()]
            filtrados = [v for v in filtrados if float(v['Quantity']) * float(v['UnitPrice']) > valor]
            for v in filtrados:
                print(f"InvoiceNo: {v['InvoiceNo']} | Total: {float(v['Quantity'])*float(v['UnitPrice']):.2f}")
        except Exception as e:
            print_caixa(f"Erro: {e}", 'amarelo')
    else:
        print_caixa("Voltando ao menu...", 'amarelo')

# Função para exportar relatório em CSV
def exportar_csv(index):
    print_caixa("\n--- Exportar Relatório em CSV ---", 'azul')
    nome = input("Nome do arquivo CSV de saída: ")

    # Solicita datas de início e fim
    try:
        data_ini_str = input("Data inicial (mm/dd/yyyy): ")
        data_fim_str = input("Data final (mm/dd/yyyy): ")

        data_ini = datetime.combine(datetime.strptime(data_ini_str, "%m/%d/%Y").date(), time(0, 0))
        data_fim = datetime.combine(datetime.strptime(data_fim_str, "%m/%d/%Y").date(), time(23, 59))
    except ValueError:
        print_caixa("Formato de data inválido. Use mm/dd/yyyy.", 'amarelo')
        return

    try:
        with open(nome, 'w', newline='', encoding='utf-8') as f:
            if not index:
                print_caixa("Nada para exportar.", 'amarelo')
                return

            campos = list(next(iter(index.values())).keys())
            writer = csv.DictWriter(f, fieldnames=campos)
            writer.writeheader()

            for v in index.values():
                data_str = v.get('InvoiceDate')
                try:
                    data_fatura = datetime.strptime(data_str, "%m/%d/%Y %H:%M")
                    if data_ini <= data_fatura <= data_fim:
                        writer.writerow(v)
                except Exception:
                    print_caixa(f"Data inválida no registro: {data_str}", 'amarelo')

        print_caixa(f"Exportado para {nome}", 'turquesa')
    except Exception as e:
        print_caixa(f"Erro ao exportar: {e}", 'amarelo')

def main():
    dados = carregar_csv_kaggle()
    if not dados:
        return
    chave_id = 'indice'  # Ajuste conforme o dataset
    index = indexar_por_id(dados, chave_id)
    while True:
        opcao = menu()
        if opcao == '0':
            print_caixa('Saindo...', 'verde')
            break
        elif opcao == '1':
            inserir_registro(index, chave_id)
        elif opcao == '2':
            buscar_por_id(index, chave_id)
        elif opcao == '3':
            listar_todos(index)
        elif opcao == '4':
            atualizar_registro(index, chave_id)
        elif opcao == '5':
            remover_registro(index, chave_id)
        elif opcao == '6':
            relatorios(index)
        elif opcao == '7':
            exportar_csv(index)
        else:
            print_caixa('Opção não implementada ou inválida.', 'amarelo')

if __name__ == '__main__':
    main()
