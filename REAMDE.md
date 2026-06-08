# 🥷 Tarefa 4 (PDI) - Detecção de Pose em Tempo Real: Kagemane no Jutsu

Este repositório contém a implementação de um classificador de mudras (selos de mão) em tempo real, desenvolvido para a disciplina de Processamento Digital de Imagens (PDI). O algoritmo foca na detecção do "Selo do Rato" (Nezumi), utilizado no *Kagemane no Jutsu* (Possessão das Sombras).

---

## 🧠 Fundamentação Conceitual da Arquitetura

Para realizar a extração das coordenadas em tempo real com alto FPS, optou-se pela arquitetura **MediaPipe Holistic**, desenvolvida pelo Google. Diferente de abordagens diretas que tentam identificar a mão inteira de uma só vez (o que é custoso devido à alta variância visual das articulações), o MediaPipe utiliza um pipeline de visão computacional em dois estágios paralelos:

1. **BlazePalm (Detector SSD):** Um modelo de detecção de objetos de estágio único (*Single Shot Detector*). Ele não procura a mão, mas sim a palma e o pulso, que formam uma estrutura rígida e quase quadrada. Isso torna a detecção inicial extremamente rápida e robusta sob diferentes condições de iluminação.
2. **Regressor de Landmarks:** Uma vez que o BlazePalm retorna a caixa delimitadora (*bounding box*) da palma, a imagem é recortada (crop). Uma segunda Rede Neural Convolucional atua exclusivamente nesse recorte para prever as coordenadas espaciais 3D de 21 pontos de referência (*landmarks*) anatômicos da mão.

O modelo de regressão foi treinado otimizando a minimização do Erro Quadrático Médio (MSE) entre as coordenadas reais do dataset e as predições da rede:

$$MSE = \frac{1}{n} \sum_{i=1}^{n} (Y_i - \hat{Y}_i)^2$$

Onde $Y_i$ representa a coordenada real e $\hat{Y}_i$ a coordenada inferida, garantindo precisão milimétrica no mapeamento.

---

## 📐 Fundamentação Matemática do Classificador

Para manter a eficiência temporal e rodar o processamento frame a frame na CPU, o classificador do Jutsu não utiliza uma nova arquitetura de Machine Learning. A validação do selo baseia-se estritamente em **Geometria Analítica** e inferência lógica aplicadas sobre os 21 *landmarks* fornecidos pelo MediaPipe.

O sistema de coordenadas das imagens digitais manipuladas pelo OpenCV possui sua origem $(0,0)$ no vértice superior esquerdo. Logo, os valores do eixo $y$ crescem em direção à base da tela.

### 1. Condição de Extensão e Flexão (O Selo do Rato)
Para validar o selo, é necessário provar matematicamente o estado fisiológico de cada dedo. A lógica compara a coordenada vertical da extremidade do dedo com a sua articulação intermediária. 

* **Dedos Estendidos (Indicador e Médio):** A coordenada $y$ da ponta deve ser estritamente menor que a coordenada da base.
    * Indicador: $y_8 < y_6$
    * Médio: $y_{12} < y_{10}$
* **Dedos Fletidos (Anelar e Mindinho):** A coordenada $y$ da ponta deve estar abaixo de sua respectiva base.
    * Anelar: $y_{16} > y_{14}$
    * Mindinho: $y_{20} > y_{18}$

### 2. Condição de Intersecção (Mãos Unidas)
A característica principal do Kagemane no Jutsu é a conexão física entre as mãos do usuário. Para comprovar essa união bidimensionalmente, o algoritmo calcula a **Distância Euclidiana** entre os pontos de referência estruturais primários (ponto $0$, localizado na base do pulso) da Mão Esquerda ($E_0$) e da Mão Direita ($D_0$):

$$d(E_0, D_0) = \sqrt{(D_{0x} - E_{0x})^2 + (D_{0y} - E_{0y})^2}$$

O sistema aplica uma porta lógica `AND` para a classificação final. O jutsu só é classificado como verdadeiro se:
1. O arranjo vetorial dos dedos atender à condição de extensão/flexão.
2. A distância euclidiana $d$ for inferior a um limiar analítico de proximidade ($t < 0.15$), calibrado empiricamente para as proporções normalizadas da imagem.

---

## 🚀 Avaliação de Performance

Devido à ausência de algoritmos iterativos densos na camada de classificação (apenas cálculos algébricos $O(1)$ por frame), o sistema atendeu ao requisito da disciplina com excelência, processando os frames em tempo real de forma ininterrupta e sem atrasos perceptíveis durante a captura contínua de vídeo.