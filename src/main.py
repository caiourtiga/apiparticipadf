"""
Aplicativo principal para classificação de pedidos de acesso à informação.
Identifica se pedidos contêm dados pessoais.
"""

import argparse
import csv
import sys
import os
from pathlib import Path
from typing import List, Dict

# Adiciona diretório src ao path
sys.path.insert(0, str(Path(__file__).parent))

from detector import PersonalDataDetector


def read_input_csv(input_path: str) -> List[Dict[str, str]]:
    """
    Lê arquivo CSV de entrada.
    
    Args:
        input_path: Caminho do arquivo CSV
        
    Returns:
        Lista de dicionários com dados do CSV
    """
    records = []
    
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            # Detecta delimitador
            sample = f.read(1024)
            f.seek(0)
            sniffer = csv.Sniffer()
            delimiter = sniffer.sniff(sample).delimiter
            
            reader = csv.DictReader(f, delimiter=delimiter)
            
            # Normaliza nomes das colunas (remove espaços, converte para minúscula)
            fieldnames = [field.strip().lower() for field in reader.fieldnames]
            
            for row in reader:
                # Normaliza chaves do dicionário
                normalized_row = {}
                for key, value in row.items():
                    normalized_key = key.strip().lower()
                    normalized_row[normalized_key] = value.strip() if value else ""
                
                records.append(normalized_row)
    
    except FileNotFoundError:
        print(f"Erro: Arquivo não encontrado: {input_path}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Erro ao ler arquivo CSV: {e}", file=sys.stderr)
        sys.exit(1)
    
    return records


def write_output_csv(output_path: str, results: List[Dict]):
    """
    Escreve resultados no arquivo CSV de saída.
    
    Args:
        output_path: Caminho do arquivo CSV de saída
        results: Lista de dicionários com resultados
    """
    try:
        with open(output_path, 'w', encoding='utf-8', newline='') as f:
            if not results:
                return
            
            fieldnames = ['ID', 'contém_dados_pessoais', 'score']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            writer.writeheader()
            for result in results:
                writer.writerow({
                    'ID': result['id'],
                    'contém_dados_pessoais': result['contains_personal_data'],
                    'score': f"{result['score']:.4f}"
                })
    
    except Exception as e:
        print(f"Erro ao escrever arquivo CSV: {e}", file=sys.stderr)
        sys.exit(1)


def process_records(records: List[Dict], use_nlp: bool = True) -> List[Dict]:
    """
    Processa registros e classifica cada um.
    
    Args:
        records: Lista de registros do CSV
        use_nlp: Se True, usa NLP para detecção de nomes
        
    Returns:
        Lista de resultados
    """
    detector = PersonalDataDetector(use_nlp=use_nlp)
    results = []
    
    # Valida estrutura dos dados
    required_fields = ['id', 'texto mascarado']
    
    for idx, record in enumerate(records, start=2):  # Começa em 2 (linha 1 é header)
        # Verifica campos obrigatórios
        missing_fields = [field for field in required_fields if field not in record]
        if missing_fields:
            print(f"Aviso: Linha {idx} está faltando campos: {missing_fields}", file=sys.stderr)
            continue
        
        record_id = record['id']
        text = record['texto mascarado']
        
        # Detecta dados pessoais
        contains_personal_data, score, details = detector.detect(text)
        
        results.append({
            'id': record_id,
            'contains_personal_data': contains_personal_data,
            'score': score,
            'details': details
        })
    
    return results


def main():
    """Função principal do aplicativo."""
    parser = argparse.ArgumentParser(
        description='Classificador de pedidos de acesso à informação - Identifica dados pessoais',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python src/main.py --input data/sample.csv --output result.csv
  python src/main.py -i data/sample.csv -o result.csv --no-nlp
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        type=str,
        required=True,
        help='Caminho do arquivo CSV de entrada (deve conter colunas: ID, Texto Mascarado)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        required=True,
        help='Caminho do arquivo CSV de saída'
    )
    
    parser.add_argument(
        '--no-nlp',
        action='store_true',
        help='Desabilita uso de NLP (apenas regex e padrões)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Modo verboso (mostra detalhes da detecção)'
    )
    
    args = parser.parse_args()
    
    # Valida arquivo de entrada
    if not os.path.exists(args.input):
        print(f"Erro: Arquivo de entrada não encontrado: {args.input}", file=sys.stderr)
        sys.exit(1)
    
    # Lê dados de entrada
    print(f"Lendo arquivo: {args.input}")
    records = read_input_csv(args.input)
    print(f"Total de registros: {len(records)}")
    
    if not records:
        print("Aviso: Nenhum registro encontrado no arquivo de entrada.", file=sys.stderr)
        sys.exit(1)
    
    # Processa registros
    print("Processando registros...")
    use_nlp = not args.no_nlp
    if not use_nlp:
        print("NLP desabilitado (usando apenas regex e padrões)")
    
    results = process_records(records, use_nlp=use_nlp)
    
    # Mostra estatísticas
    total = len(results)
    positive = sum(1 for r in results if r['contains_personal_data'])
    negative = total - positive
    
    print(f"\nEstatísticas:")
    print(f"  Total processado: {total}")
    print(f"  Com dados pessoais: {positive} ({positive/total*100:.1f}%)")
    print(f"  Sem dados pessoais: {negative} ({negative/total*100:.1f}%)")
    
    # Escreve resultados
    print(f"\nEscrevendo resultados: {args.output}")
    write_output_csv(args.output, results)
    
    # Modo verboso: mostra alguns exemplos
    if args.verbose:
        print("\nExemplos de detecção:")
        for i, result in enumerate(results[:5]):  # Primeiros 5
            status = "SIM" if result['contains_personal_data'] else "NÃO"
            print(f"  ID {result['id']}: {status} (score: {result['score']:.4f})")
            if result['details'].get('names_detected'):
                print(f"    Nomes detectados: {result['details']['names_detected']}")
            if result['details'].get('regex_stats'):
                stats = result['details']['regex_stats']
                detected = [k for k, v in stats.items() if v > 0]
                if detected:
                    print(f"    Padrões detectados: {', '.join(detected)}")
    
    print("\nProcessamento concluído!")


if __name__ == '__main__':
    main()
