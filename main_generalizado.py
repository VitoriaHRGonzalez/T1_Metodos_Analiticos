#!/usr/bin/env python3
"""
Simulador Generalizado de Rede de Filas
Suporta qualquer topologia definida em arquivo YAML
"""

from rede_filas import RedeFilas
import sys
import os

def main():
    if len(sys.argv) > 1:
        config_file = sys.argv[1]
    else:
        config_file = "modelo_exemplo.yml"
    
    if not os.path.exists(config_file):
        print(f"Erro: Arquivo de configuração '{config_file}' não encontrado.")
        print("Uso: python main_generalizado.py [arquivo_config.yml]")
        return
    
    print(f"Carregando configuração de: {config_file}")
    print("=" * 60)
    
    try:
        rede = RedeFilas(config_file)
        resultado = rede.simular(
            num_random=100000,
            tempo_primeira_chegada=2.0
        )
        
        print(f"\n=== RESULTADOS DA SIMULAÇÃO ===")
        print(f"Tempo global da simulação: {resultado['tempo_global']:.2f}")
        print(f"Números aleatórios utilizados: {resultado['numeros_aleatorios_usados']}")
        print("=" * 60)
        
        for fila_id, dados_fila in resultado['filas'].items():
            print(f"\n=== FILA {fila_id.upper()} ===")
            print(f"Perdas de clientes: {dados_fila['perdas']}")
            
            print("\nDistribuição de Probabilidade dos Estados:")
            distribuicao = dados_fila['distribuicao']
            for estado in sorted(distribuicao.keys()):
                prob = distribuicao[estado]
                print(f"P{fila_id[-1]}({estado}) = {prob:.4f}")
            
            print(f"\nTempos Acumulados por Estado:")
            tempo_estado = dados_fila['tempo_estado']
            for estado in sorted(tempo_estado.keys()):
                tempo = tempo_estado[estado]
                print(f"Estado {estado}: {tempo:.2f} unidades de tempo")
        
        print("\n" + "=" * 60)
        print("Simulação concluída com sucesso!")
        
    except Exception as e:
        print(f"Erro durante a simulação: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
