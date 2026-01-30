"""
Módulo de pré-processamento de texto.
Normaliza e prepara textos para análise.
"""

import re


def normalize_text(text: str) -> str:
    """
    Normaliza o texto para análise.
    
    Args:
        text: Texto original
        
    Returns:
        Texto normalizado
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Remove espaços múltiplos
    text = re.sub(r'\s+', ' ', text)
    
    # Remove espaços no início e fim
    text = text.strip()
    
    return text


def clean_text(text: str) -> str:
    """
    Limpa o texto mantendo estrutura importante.
    
    Args:
        text: Texto a ser limpo
        
    Returns:
        Texto limpo
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Normaliza quebras de linha
    text = text.replace('\r\n', ' ').replace('\n', ' ').replace('\r', ' ')
    
    # Remove caracteres especiais desnecessários, mas mantém pontuação básica
    # Mantém: letras, números, espaços, pontos, vírgulas, hífens, parênteses, @
    text = re.sub(r'[^\w\s.,\-()@]', ' ', text)
    
    # Normaliza espaços
    text = normalize_text(text)
    
    return text


def extract_sentences(text: str) -> list:
    """
    Extrai sentenças do texto.
    
    Args:
        text: Texto completo
        
    Returns:
        Lista de sentenças
    """
    if not text:
        return []
    
    # Divide por pontuação de fim de sentença
    sentences = re.split(r'[.!?]+', text)
    
    # Remove sentenças vazias e normaliza
    sentences = [normalize_text(s) for s in sentences if normalize_text(s)]
    
    return sentences
