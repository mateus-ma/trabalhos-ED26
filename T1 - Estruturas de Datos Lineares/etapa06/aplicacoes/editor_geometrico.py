"""Geometria plana: validação antes de confirmar qualquer edição."""
import math
import csv
from estruturas.lista_dupla import ListaDupla

EPS = 1e-9

def cruz(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def sobre(a,b,c):
    return abs(cruz(a,b,c)) <= EPS and all(min(a[k],b[k])-EPS <= c[k] <= max(a[k],b[k])+EPS for k in (0,1))

def intersectam(a,b,c,d):
    p,q,r,s = cruz(a,b,c),cruz(a,b,d),cruz(c,d,a),cruz(c,d,b)
    return ((p>EPS and q<-EPS or q>EPS and p<-EPS) and (r>EPS and s<-EPS or s>EPS and r<-EPS)) or sobre(a,b,c) or sobre(a,b,d) or sobre(c,d,a) or sobre(c,d,b)

def validar(pontos, fechada, normalizar_fecho=True):
    p = [(float(x),float(y)) for x,y in pontos]
    if normalizar_fecho and fechada and len(p)>1 and p[0]==p[-1]: p.pop()
    if len(p)<(3 if fechada else 2): raise ValueError('Vértices insuficientes')
    if any(not math.isfinite(v) for xy in p for v in xy): raise ValueError('Coordenadas não finitas')
    if len(set(p)) != len(p): raise ValueError('Vértices repetidos')
    e = list(zip(p,p[1:]+([p[0]] if fechada else [])))
    for i,(a,b) in enumerate(e):
        for j in range(i+1,len(e)):
            c,d=e[j]
            if j==i+1 or (fechada and i==0 and j==len(e)-1):
                # Segmentos adjacentes podem compartilhar apenas o extremo.
                comum = b if j==i+1 else a
                u = a if j==i+1 else b
                v = d if j==i+1 else c
                if sobre(comum,u,v) or sobre(comum,v,u): raise ValueError('Lados sobrepostos')
            elif intersectam(a,b,c,d): raise ValueError('Lados se cruzam ou se tocam')
    return p

def ler_figuras(texto):
    """Blocos separados por linha vazia; pares x,y ou x;y ou x y."""
    blocos=[]; atual=[]
    for linha in texto.splitlines():
        linha=linha.strip()
        if not linha:
            if atual: blocos.append(atual); atual=[]
            continue
        campos=linha.replace(';',',').split(',') if ',' in linha or ';' in linha else linha.split()
        if [c.strip().lower() for c in campos]==['x','y']: continue
        if len(campos)!=2: raise ValueError('Cada linha deve conter x,y')
        atual.append(tuple(map(float,campos)))
    if atual: blocos.append(atual)
    if not blocos: raise ValueError('Nenhuma figura encontrada')
    return blocos

class Figura:
    def __init__(self, nome, pontos, fechada=True):
        self.nome=nome
        self.fechada=fechada
        self._confirmar(pontos, normalizar_fecho=True)

    def _confirmar(self,pontos, normalizar_fecho=False):
        self.vertices=ListaDupla(validar(pontos,self.fechada,normalizar_fecho),circular=self.fechada)

    def comprimento(self):
        p=list(self.vertices)
        return sum(math.dist(a,b) for a,b in zip(p,p[1:]+([p[0]] if self.fechada else [])))
    perimetro=comprimento

    def editar(self,i,ponto):
        self.vertices._validar_indice(i)
        p=list(self.vertices); p[i]=ponto; self._confirmar(p)

    def editar_intervalo(self, inicio, pontos):
        novos = list(pontos)
        p = list(self.vertices)
        if not novos or not 0 <= inicio <= len(p)-len(novos):
            raise IndexError("Intervalo inválido")
        p[inicio:inicio+len(novos)] = novos
        self._confirmar(p)

    def transformar(self,inicio,fim,funcao):
        p=list(self.vertices)
        if not 0<=inicio<=fim<len(p): raise IndexError('Intervalo inválido')
        for i in range(inicio,fim+1): p[i]=funcao(*p[i])
        self._confirmar(p)

    def transladar(self,dx,dy,inicio=0,fim=None):
        self.transformar(inicio,len(self.vertices)-1 if fim is None else fim,lambda x,y:(x+dx,y+dy))

    def escalar(self,fator,inicio=0,fim=None):
        if fator<=0: raise ValueError('Fator deve ser positivo')
        self.transformar(inicio,len(self.vertices)-1 if fim is None else fim,lambda x,y:(x*fator,y*fator))

    def concatenar(self,outra,i,j,nome):
        if not self.fechada or not outra.fechada or outra is self: raise ValueError('Selecione duas figuras fechadas distintas')
        self.vertices._validar_indice(i); outra.vertices._validar_indice(j)
        a,b=list(self.vertices),list(outra.vertices)
        a=a[i+1:]+a[:i+1]; b=b[j+1:]+b[:j+1]
        for caminho in (b,b[::-1]):
            try: return Figura(nome,a+caminho,True)
            except ValueError: pass
        raise ValueError('Não há conexão válida entre os lados escolhidos')

    def sweep(self,i,trajetoria):
        p=list(self.vertices)
        if not 0<=i<len(p)-(not self.fechada): raise IndexError('Lado inválido')
        j=(i+1)%len(p); a,b=p[i],p[j]
        t=list(trajetoria)
        if len(t)<2: raise ValueError('Trajetória precisa de dois pontos')
        desloc=[(x-t[0][0],y-t[0][1]) for x,y in t[1:]]
        ida=[(a[0]+x,a[1]+y) for x,y in desloc]
        volta=[(b[0]+x,b[1]+y) for x,y in reversed(desloc)]
        self._confirmar(p[:i+1]+ida+volta+p[i+1:])
