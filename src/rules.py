"""
Módulo de regras de detecção de dados pessoais usando regex.
Detecta padrões comuns de identificação pessoal no Brasil.
"""

import re
from typing import List, Tuple, Dict


class RegexDetector:
    """Detector de dados pessoais usando expressões regulares."""
    
    def __init__(self):
        """Inicializa os padrões regex para detecção."""
        # CPF: 11 dígitos, pode ter formatação XXX.XXX.XXX-XX ou apenas números
        self.cpf_pattern = re.compile(
            r'\b\d{3}[.\s-]?\d{3}[.\s-]?\d{3}[.\s-]?\d{2}\b'
        )
        
        # RG: geralmente 7-9 dígitos, pode ter formatação XX.XXX.XXX-X
        self.rg_pattern = re.compile(
            r'\b\d{1,2}[.\s-]?\d{3}[.\s-]?\d{3}[.\s-]?\d{1}\b'
        )
        
        # Telefone: (XX) XXXXX-XXXX ou (XX) XXXX-XXXX ou variações
        self.phone_pattern = re.compile(
            r'\(?\d{2}\)?[\s.-]?\d{4,5}[\s.-]?\d{4}\b'
        )
        
        # E-mail: padrão básico de e-mail
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        )
        
        # CNPJ: 14 dígitos, formato XX.XXX.XXX/XXXX-XX
        self.cnpj_pattern = re.compile(
            r'\b\d{2}[.\s-]?\d{3}[.\s-]?\d{3}[.\s-]?\d{4}[.\s-]?\d{2}\b'
        )
        
        # CEP: 8 dígitos, formato XXXXX-XXX ou XXXXXXXX
        self.cep_pattern = re.compile(
            r'\b\d{5}[\s-]?\d{3}\b'
        )
        
        # Padrões de identificação indireta
        # Matrícula, protocolo, número de processo
        self.registration_pattern = re.compile(
            r'\b(matr[íi]cula|protocolo|processo|n[úu]mero)\s*[:\-]?\s*\d{4,}\b',
            re.IGNORECASE
        )
        
        # Endereço completo (rua, número, bairro)
        self.address_pattern = re.compile(
            r'\b(rua|avenida|av\.|r\.|quadra|q\.|conjunto|conj\.|lote|setor)\s+[^,]+,\s*\d+',
            re.IGNORECASE
        )
    
    def validate_cpf(self, cpf: str) -> bool:
        """
        Valida CPF usando algoritmo de dígitos verificadores.
        
        Args:
            cpf: String com CPF (pode ter formatação)
            
        Returns:
            True se CPF é válido, False caso contrário
        """
        # Remove formatação
        cpf_clean = re.sub(r'[^\d]', '', cpf)
        
        # Verifica se tem 11 dígitos
        if len(cpf_clean) != 11:
            return False
        
        # Verifica se todos os dígitos são iguais (CPF inválido)
        if len(set(cpf_clean)) == 1:
            return False
        
        # Validação dos dígitos verificadores
        def calculate_digit(cpf_digits: str, weights: List[int]) -> int:
            sum_val = sum(int(cpf_digits[i]) * weights[i] for i in range(len(weights)))
            remainder = sum_val % 11
            return 0 if remainder < 2 else 11 - remainder
        
        # Valida primeiro dígito verificador
        weights_1 = list(range(10, 1, -1))
        digit_1 = calculate_digit(cpf_clean[:9], weights_1)
        if int(cpf_clean[9]) != digit_1:
            return False
        
        # Valida segundo dígito verificador
        weights_2 = list(range(11, 1, -1))
        digit_2 = calculate_digit(cpf_clean[:10], weights_2)
        if int(cpf_clean[10]) != digit_2:
            return False
        
        return True
    
    def detect_patterns(self, text: str) -> Dict[str, List[Tuple[str, float]]]:
        """
        Detecta padrões de dados pessoais no texto.
        
        Args:
            text: Texto a ser analisado
            
        Returns:
            Dicionário com padrões detectados e suas confianças
        """
        results = {
            'cpf': [],
            'rg': [],
            'phone': [],
            'email': [],
            'cnpj': [],
            'cep': [],
            'registration': [],
            'address': []
        }
        
        # Detecta CPF com validação
        for match in self.cpf_pattern.finditer(text):
            cpf = match.group()
            if self.validate_cpf(cpf):
                results['cpf'].append((cpf, 0.95))  # Alta confiança se validado
        
        # Detecta RG
        for match in self.rg_pattern.finditer(text):
            rg = match.group()
            # RG tem menos validação, mas padrão é forte
            results['rg'].append((rg, 0.85))
        
        # Detecta telefone
        for match in self.phone_pattern.finditer(text):
            phone = match.group()
            results['phone'].append((phone, 0.90))
        
        # Detecta e-mail
        for match in self.email_pattern.finditer(text):
            email = match.group()
            results['email'].append((email, 0.95))
        
        # Detecta CNPJ (pode ser contexto de pessoa jurídica, mas ainda é dado pessoal)
        for match in self.cnpj_pattern.finditer(text):
            cnpj = match.group()
            results['cnpj'].append((cnpj, 0.80))
        
        # Detecta CEP (identificação indireta de localização)
        for match in self.cep_pattern.finditer(text):
            cep = match.group()
            results['cep'].append((cep, 0.70))
        
        # Detecta padrões de matrícula/protocolo
        for match in self.registration_pattern.finditer(text):
            reg = match.group()
            results['registration'].append((reg, 0.75))
        
        # Detecta endereços
        for match in self.address_pattern.finditer(text):
            address = match.group()
            results['address'].append((address, 0.80))
        
        return results
    
    def get_detection_score(self, text: str) -> Tuple[bool, float, Dict[str, int]]:
        """
        Calcula score de detecção de dados pessoais.
        
        Args:
            text: Texto a ser analisado
            
        Returns:
            Tupla (contém_dados_pessoais, score, estatísticas)
        """
        patterns = self.detect_patterns(text)
        
        # Conta ocorrências por tipo
        stats = {key: len(matches) for key, matches in patterns.items()}
        
        # Calcula score ponderado
        weights = {
            'cpf': 0.95,
            'rg': 0.85,
            'phone': 0.90,
            'email': 0.95,
            'cnpj': 0.80,
            'cep': 0.70,
            'registration': 0.75,
            'address': 0.80
        }
        
        # Score máximo por tipo (normalizado)
        max_scores = {
            'cpf': 0.30,
            'rg': 0.20,
            'phone': 0.20,
            'email': 0.20,
            'cnpj': 0.15,
            'cep': 0.10,
            'registration': 0.10,
            'address': 0.15
        }
        
        total_score = 0.0
        has_strong_match = False
        
        # Padrões fortes (CPF, RG, telefone, e-mail) indicam dados pessoais definitivos
        strong_patterns = ['cpf', 'rg', 'phone', 'email']
        for pattern_type in strong_patterns:
            if stats[pattern_type] > 0:
                has_strong_match = True
                total_score += max_scores[pattern_type]
        
        # Padrões médios contribuem para o score
        medium_patterns = ['cnpj', 'address']
        for pattern_type in medium_patterns:
            if stats[pattern_type] > 0:
                total_score += max_scores[pattern_type] * 0.7
        
        # Padrões fracos (identificação indireta) contribuem menos
        weak_patterns = ['cep', 'registration']
        for pattern_type in weak_patterns:
            if stats[pattern_type] > 0:
                total_score += max_scores[pattern_type] * 0.5
        
        # Normaliza score para 0-1
        total_score = min(total_score, 1.0)
        
        # Se tem padrão forte, força positivo
        if has_strong_match:
            return (True, max(total_score, 0.8), stats)
        
        # Threshold para padrões médios/fracos
        threshold = 0.3
        contains_personal_data = total_score >= threshold
        
        return (contains_personal_data, total_score, stats)
