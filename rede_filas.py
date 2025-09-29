import heapq
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from LGC import LCG
from yaml_parser import SimpleYAMLParser

@dataclass(order=True)
class Evento:
    tempo: float
    tipo: str = field(compare=False)      
    fila_id: str = field(compare=False)
    servidor: int = field(compare=False, default=None)
    cliente_id: int = field(compare=False, default=None)

class Fila:
    def __init__(self, id_fila: str, config: dict):
        self.id = id_fila
        self.c = config.get('servers', 1)
        self.K = config.get('capacity', float('inf'))
        self.service_min = config.get('service_min', 1.0)
        self.service_max = config.get('service_max', 2.0)
        
        self.num_clientes = 0
        self.servidores = [0] * self.c
        self.perdas = 0
        self.tempo_estado = {}
        
        self.destinos = config.get('routing', {})
        
    def acumula_tempo(self, delta: float):
        """Acumula tempo no estado atual"""
        estado = self.num_clientes
        self.tempo_estado[estado] = self.tempo_estado.get(estado, 0.0) + delta
        
    def pode_aceitar_cliente(self) -> bool:
        """Verifica se a fila pode aceitar mais um cliente"""
        return self.num_clientes < self.K
        
    def tem_servidor_livre(self) -> bool:
        """Verifica se há servidor livre"""
        return any(s == 0 for s in self.servidores)
        
    def ocupar_servidor(self) -> int:
        """Ocupa um servidor livre e retorna seu índice"""
        for i in range(self.c):
            if self.servidores[i] == 0:
                self.servidores[i] = 1
                return i
        return -1
        
    def liberar_servidor(self, servidor_id: int):
        """Libera um servidor"""
        if 0 <= servidor_id < self.c:
            self.servidores[servidor_id] = 0

class RedeFilas:
    def __init__(self, config_file: str):
        self.filas = {}
        self.chegadas_externas = {}
        self.rng = None
        self.carregar_configuracao(config_file)
        
    def carregar_configuracao(self, config_file: str):
        """Carrega configuração do arquivo YAML"""
        parser = SimpleYAMLParser()
        config = parser.load(config_file)
            
        geral = config.get('general', {})
        seed = geral.get('seed', 42)
        self.rng = LCG(seed=seed)
        
        filas_config = config.get('queues', {})
        for fila_id, fila_config in filas_config.items():
            self.filas[fila_id] = Fila(fila_id, fila_config)
            
        self.chegadas_externas = config.get('arrivals', {})
        
    def simular(self, num_random: int = 100000, tempo_primeira_chegada: float = 2.0):
        """Executa a simulação da rede de filas"""
        eventos = []
        tempo_atual = 0.0
        ultimo_tempo = 0.0
        cliente_id = 0
        
        def agendar(evento):
            heapq.heappush(eventos, evento)
            
        for fila_id, config_chegada in self.chegadas_externas.items():
            if config_chegada.get('enabled', True):
                agendar(Evento(
                    tempo=tempo_primeira_chegada,
                    tipo="chegada",
                    fila_id=fila_id,
                    cliente_id=cliente_id
                ))
                cliente_id += 1
                
        while eventos and self.rng.count < num_random:
            evento = heapq.heappop(eventos)
            tempo_atual = evento.tempo
            delta = tempo_atual - ultimo_tempo
            
            for fila in self.filas.values():
                fila.acumula_tempo(delta)
                
            ultimo_tempo = tempo_atual
            
            if evento.tipo == "chegada":
                self._processar_chegada(evento, eventos, tempo_atual, cliente_id)
                if evento.fila_id in self.chegadas_externas:
                    cliente_id += 1
                    
            elif evento.tipo == "saida":
                cliente_id = self._processar_saida(evento, eventos, tempo_atual, cliente_id)
                
            if self.rng.count >= num_random:
                break
                
        return self._gerar_relatorio(ultimo_tempo)
        
    def _processar_chegada(self, evento, eventos, tempo_atual, cliente_id):
        """Processa evento de chegada"""
        fila = self.filas[evento.fila_id]
        
        if evento.fila_id in self.chegadas_externas:
            config_chegada = self.chegadas_externas[evento.fila_id]
            if self.rng.count < 100000:
                inter_min = config_chegada.get('min', 1.0)
                inter_max = config_chegada.get('max', 4.0)
                intervalo = inter_min + (inter_max - inter_min) * self.rng.next()
                
                heapq.heappush(eventos, Evento(
                    tempo=tempo_atual + intervalo,
                    tipo="chegada",
                    fila_id=evento.fila_id,
                    cliente_id=cliente_id
                ))
        
        if fila.pode_aceitar_cliente():
            fila.num_clientes += 1
            
            if fila.tem_servidor_livre():
                servidor_id = fila.ocupar_servidor()
                if self.rng.count < 100000:
                    tempo_servico = (fila.service_min + 
                                   (fila.service_max - fila.service_min) * self.rng.next())
                    
                    heapq.heappush(eventos, Evento(
                        tempo=tempo_atual + tempo_servico,
                        tipo="saida",
                        fila_id=fila.id,
                        servidor=servidor_id,
                        cliente_id=evento.cliente_id
                    ))
        else:
            fila.perdas += 1
            
    def _processar_saida(self, evento, eventos, tempo_atual, cliente_id):
        """Processa evento de saída"""
        fila = self.filas[evento.fila_id]
        fila.num_clientes -= 1
        fila.liberar_servidor(evento.servidor)
        
        if fila.num_clientes >= fila.c:
            servidor_id = fila.ocupar_servidor()
            if self.rng.count < 100000:
                tempo_servico = (fila.service_min + 
                               (fila.service_max - fila.service_min) * self.rng.next())
                
                heapq.heappush(eventos, Evento(
                    tempo=tempo_atual + tempo_servico,
                    tipo="saida",
                    fila_id=fila.id,
                    servidor=servidor_id,
                    cliente_id=evento.cliente_id
                ))
        
        if fila.destinos:
            if self.rng.count < 100000:
                rand_val = self.rng.next()
                prob_acum = 0.0
                
                for destino, probabilidade in fila.destinos.items():
                    prob_acum += probabilidade
                    if rand_val <= prob_acum:
                        if destino != "exit":
                            heapq.heappush(eventos, Evento(
                                tempo=tempo_atual,
                                tipo="chegada",
                                fila_id=destino,
                                cliente_id=evento.cliente_id
                            ))
                        break
                        
        return cliente_id
        
    def _gerar_relatorio(self, tempo_total):
        """Gera relatório final da simulação"""
        resultado = {
            "tempo_global": tempo_total,
            "numeros_aleatorios_usados": self.rng.count,
            "filas": {}
        }
        
        for fila_id, fila in self.filas.items():
            distribuicao = {}
            for estado, tempo in fila.tempo_estado.items():
                distribuicao[estado] = tempo / tempo_total if tempo_total > 0 else 0.0
                
            resultado["filas"][fila_id] = {
                "perdas": fila.perdas,
                "tempo_estado": fila.tempo_estado,
                "distribuicao": distribuicao
            }
            
        return resultado
