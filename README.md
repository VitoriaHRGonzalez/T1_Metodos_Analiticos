# T1 - Simulador Generalizado de Rede de Filas

Esta pasta contém a implementação completa do simulador generalizado de rede de filas desenvolvido para o T1 pelas alunas Luana, Thaysa, Samara e Vitoria.

## Arquivos Incluídos

### Arquivos Principais
- **`main_generalizado.py`** - Programa principal para executar simulações
- **`rede_filas.py`** - Classes principais do simulador (RedeFilas, Fila, Evento)
- **`LGC.py`** - Gerador de números pseudoaleatórios (Linear Congruential Generator)
- **`yaml_parser.py`** - Parser YAML customizado (sem dependências externas)

### Arquivos de Configuração e Resultados
- **`modelo_exemplo.yml`** - Arquivo de configuração do modelo especificado
- **`resultados_validacao.txt`** - Resultados da simulação de validação
- **`requirements.txt`** - Informações sobre dependências (nenhuma externa)

## Como Executar

### Simulação com Modelo de Exemplo
```bash
python3 main_generalizado.py
```

### Simulação com Arquivo Personalizado
```bash
python3 main_generalizado.py modelo_exemplo.yml
```

## Modelo Implementado

O arquivo `modelo_exemplo.yml` implementa o modelo especificado no enunciado:

- **Fila 1**: G/G/1 (1 servidor, capacidade infinita)
- **Fila 2**: G/G/2/5 (2 servidores, capacidade 5)  
- **Fila 3**: G/G/2/10 (2 servidores, capacidade 10)

### Roteamento
- Chegadas externas → Fila 1 (intervalo 2-4 min)
- Fila 1 → 80% Fila 2, 20% Fila 3 (serviço 1-2 min)
- Fila 2 → 20% saída, 50% Fila 3 (serviço 4-6 min)
- Fila 3 → 30% saída, 70% Fila 2 (serviço 5-15 min)

## Parâmetros de Validação

- **100.000 números aleatórios** utilizados
- **Primeiro cliente chega em t=2.0**
- **Filas inicialmente vazias**

## Resultados da Validação

Conforme documentado em `resultados_validacao.txt`:
- **Tempo global**: 46.137,66 unidades
- **Perdas**: Fila1=0, Fila2=1.117, Fila3=2.804
- **Distribuições de probabilidade** calculadas para cada fila

## Características Técnicas

- Suporte a qualquer topologia de rede de filas
- Configuração via arquivo YAML
- Roteamento probabilístico
- Capacidades finitas e infinitas
- Múltiplos servidores por fila
- Sem dependências externas
- Relatórios detalhados de desempenho

## Requisitos

- Python 3.7 ou superior
- Nenhuma dependência externa (usa apenas bibliotecas padrão do Python)

---

**Desenvolvido para**: Métodos Analíticos - T1 Módulo 8  
**Data**: Setembro 2025
