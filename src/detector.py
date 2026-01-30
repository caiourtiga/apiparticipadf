"""
Módulo principal de detecção de dados pessoais.
Combina regex, NLP e regras de decisão.
"""

import re
from typing import Tuple, Dict, Optional

# Importa spaCy opcionalmente (pode não estar instalado)
try:
    import spacy
    from spacy.lang.pt import Portuguese
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    spacy = None
    Portuguese = None

# Importações relativas ou absolutas dependendo do contexto
try:
    from .rules import RegexDetector
    from .preprocess import normalize_text, clean_text
except ImportError:
    # Se importação relativa falhar, tenta absoluta
    from rules import RegexDetector
    from preprocess import normalize_text, clean_text


class PersonalDataDetector:
    """
    Detector híbrido de dados pessoais.
    Combina regex, NLP (NER) e regras de decisão.
    """
    
    def __init__(self, use_nlp: bool = True):
        """
        Inicializa o detector.
        
        Args:
            use_nlp: Se True, usa spaCy para NER (requer modelo instalado)
        """
        self.regex_detector = RegexDetector()
        self.use_nlp = use_nlp
        self.nlp = None
        
        # Tenta carregar modelo spaCy se solicitado
        if use_nlp and SPACY_AVAILABLE:
            try:
                # Tenta carregar modelo português
                self.nlp = spacy.load("pt_core_news_sm")
            except (OSError, IOError):
                # Se modelo não estiver disponível, cria pipeline básico
                try:
                    if Portuguese is not None:
                        self.nlp = Portuguese()
                        # Adiciona componentes básicos
                        if not self.nlp.has_pipe("ner"):
                            # Tenta adicionar NER básico
                            pass
                    else:
                        self.use_nlp = False
                        self.nlp = None
                except Exception:
                    # Se falhar, desabilita NLP
                    self.use_nlp = False
                    self.nlp = None
        elif use_nlp and not SPACY_AVAILABLE:
            # spaCy não está instalado, desabilita NLP
            self.use_nlp = False
            self.nlp = None
    
    def detect_names_nlp(self, text: str) -> list:
        """
        Detecta nomes de pessoas usando NLP (NER).
        
        Args:
            text: Texto a ser analisado
            
        Returns:
            Lista de nomes detectados
        """
        if not self.use_nlp or not self.nlp:
            return []
        
        try:
            doc = self.nlp(text)
            names = []
            
            # Extrai entidades do tipo PERSON
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    # Filtra nomes com pelo menos 2 palavras (nome + sobrenome)
                    name_text = ent.text.strip()
                    if len(name_text.split()) >= 2:
                        names.append(name_text)
            
            return names
        except Exception:
            # Em caso de erro, retorna lista vazia
            return []
    
    def detect_names_pattern(self, text: str) -> list:
        """
        Detecta nomes usando padrões heurísticos.
        Útil quando NLP não está disponível.
        
        Args:
            text: Texto a ser analisado
            
        Returns:
            Lista de possíveis nomes
        """
        names = []
        
        # Padrão 1: "nome da pessoa", "nome do cidadão", etc.
        name_context_pattern = re.compile(
            r'\b(nome|sr\.|sra\.|senhor|senhora|requerente|solicitante)\s+(?:da|do|de)?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            re.IGNORECASE
        )
        
        for match in name_context_pattern.finditer(text):
            possible_name = match.group(2)
            # Valida se parece com nome (pelo menos 2 palavras, começando com maiúscula)
            words = possible_name.split()
            if len(words) >= 2 and all(w[0].isupper() for w in words if w):
                names.append(possible_name)
        
        # Padrão 2: "cidadão Nome", "requerente Nome", "do senhor Nome", etc.
        # Captura nome após palavras-chave, mas não inclui a palavra-chave no nome
        name_after_context_pattern = re.compile(
            r'\b(?:cidad[ãa]o|requerente|solicitante|sr\.|sra\.|senhor|senhora)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+(?:\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+)*)',
            re.IGNORECASE
        )
        
        for match in name_after_context_pattern.finditer(text):
            possible_name = match.group(1)
            words = possible_name.split()
            # Valida: pelo menos 2 palavras, começando com maiúscula
            if len(words) >= 2:
                # Verifica se todas as palavras começam com maiúscula (flexível com acentos)
                if all(w and (w[0].isupper() or w[0] in 'ÁÉÍÓÚÂÊÔÃÕÇ') for w in words):
                    names.append(possible_name)
        
        # Padrão 2b: "do cidadão Nome", "da pessoa Nome"
        name_after_do_da_pattern = re.compile(
            r'\b(?:do|da)\s+(?:cidad[ãa]o|pessoa|requerente|solicitante)\s+([A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+(?:\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+)*)',
            re.IGNORECASE
        )
        
        for match in name_after_do_da_pattern.finditer(text):
            possible_name = match.group(1)
            words = possible_name.split()
            if len(words) >= 2:
                if all(w and (w[0].isupper() or w[0] in 'ÁÉÍÓÚÂÊÔÃÕÇ') for w in words):
                    names.append(possible_name)
        
        # Padrão 3: "identificado como Nome", "denominado Nome"
        name_identified_pattern = re.compile(
            r'\b(identificado|denominado|chamado)\s+(?:como|por)?\s+([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            re.IGNORECASE
        )
        
        for match in name_identified_pattern.finditer(text):
            possible_name = match.group(2)
            words = possible_name.split()
            if len(words) >= 2 and all(w[0].isupper() for w in words if w):
                names.append(possible_name)
        
        # Padrão 4: sequências de palavras iniciadas com maiúscula (possíveis nomes)
        # Mas apenas em contextos específicos
        capitalized_pattern = re.compile(
            r'\b([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'
        )
        
        # Contextos que indicam nome (expandido)
        name_indicators = [
            'nome', 'chamado', 'identificado', 'denominado',
            'sr', 'sra', 'senhor', 'senhora', 'requerente',
            'cidadão', 'solicitante', 'pessoa', 'indivíduo'
        ]
        
        for match in capitalized_pattern.finditer(text):
            # Verifica se há indicador de nome próximo (80 caracteres antes ou depois)
            start = max(0, match.start() - 80)
            end = min(len(text), match.end() + 80)
            context = text[start:end].lower()
            
            if any(indicator in context for indicator in name_indicators):
                possible_name = match.group(1)
                words = possible_name.split()
                # Filtra: pelo menos 2 palavras, não muito longas, não são siglas
                # Exclui palavras comuns que não são nomes
                common_words = {'rua', 'avenida', 'av', 'quadra', 'setor', 'bairro', 
                               'cidade', 'estado', 'brasil', 'brasília', 'df'}
                if (len(words) >= 2 and 
                    all(len(w) > 2 for w in words) and
                    not all(w.isupper() for w in words) and
                    not any(w.lower() in common_words for w in words)):
                    names.append(possible_name)
        
        return list(set(names))  # Remove duplicatas
    
    def detect(self, text: str) -> Tuple[bool, float, Dict]:
        """
        Detecta se o texto contém dados pessoais.
        
        Args:
            text: Texto a ser analisado
            
        Returns:
            Tupla (contém_dados_pessoais, score, detalhes)
        """
        if not text or not isinstance(text, str):
            return (False, 0.0, {})
        
        # Normaliza texto
        text_clean = clean_text(text)
        text_normalized = normalize_text(text_clean)
        
        if not text_normalized:
            return (False, 0.0, {})
        
        # Detecção por regex (padrões fortes)
        regex_result, regex_score, regex_stats = self.regex_detector.get_detection_score(text_normalized)
        
        # Detecção de nomes
        names_nlp = []
        names_pattern = []
        
        if self.use_nlp and self.nlp:
            names_nlp = self.detect_names_nlp(text_normalized)
        
        # Sempre tenta padrões heurísticos como fallback
        names_pattern = self.detect_names_pattern(text_normalized)
        
        # Combina nomes detectados
        all_names = list(set(names_nlp + names_pattern))
        
        # Calcula score de nomes
        name_score = 0.0
        if all_names:
            # Cada nome único adiciona ao score (aumentado para melhor recall)
            name_score = min(len(all_names) * 0.20, 0.50)  # Máximo 0.50
        
        # Combina scores
        # Regex tem prioridade (padrões mais confiáveis)
        if regex_result:
            # Se regex detectou padrão forte, força positivo
            final_score = max(regex_score, name_score + 0.3)
            contains_personal_data = True
        else:
            # Combina scores de regex e nomes
            final_score = regex_score + name_score
            # Threshold ajustado para alta sensibilidade (recall)
            # Reduzido para 0.15 para capturar mais casos com nomes
            threshold = 0.15
            contains_personal_data = final_score >= threshold
        
        # Normaliza score final
        final_score = min(final_score, 1.0)
        
        # Prepara detalhes
        details = {
            'regex_score': regex_score,
            'regex_detected': regex_result,
            'regex_stats': regex_stats,
            'names_detected': all_names,
            'name_score': name_score,
            'final_score': final_score
        }
        
        return (contains_personal_data, final_score, details)
