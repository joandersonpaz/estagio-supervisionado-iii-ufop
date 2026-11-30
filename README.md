# Estágio Supervisionado de Ensino III: o equilíbrio como eixo

Trabalhos e recursos didáticos produzidos no **Estágio Supervisionado de Ensino III** (DTE040) do curso de Licenciatura em Matemática, na modalidade a distância, da **Universidade Federal de Ouro Preto (UFOP)**, polo Ipatinga (MG), em 2026.

- **Autor:** Joanderson Rodrigues Paz
- **Escola-campo:** Escola Municipal Deolinda Tavares Lamego, Ipatinga (MG)
- **Turmas:** duas turmas do 8º ano do Ensino Fundamental
- **Período:** 01/09/2026 a 08/12/2026

> Material de caráter acadêmico, não publicado em periódico ou editora. Este repositório reúne os trabalhos para consulta e para a citação nos relatórios do estágio.

---

## Sobre a proposta

Durante a regência de sistemas de equações (22/09/2026), observou-se que parte dos alunos resolvia equações com regras decoradas ("passa para o outro lado"), sem compreender que a operação deve ser aplicada aos **dois membros da igualdade**. A mesma dificuldade reapareceu mais tarde em outros conteúdos:

- nos **sistemas** pelo método da adição;
- na **regra de três**;
- na **análise e interpretação de dados** estatísticos.

A partir da intervenção da coordenação pedagógica com notas de dinheiro e da ideia da balança, a proposta passou a tratar o **equilíbrio** como eixo comum. Esse eixo atravessa:

- a equação (a balança de dois pratos);
- o sistema (somar duas balanças equilibradas);
- a regra de três (igualdade entre razões);
- a média (o ponto de equilíbrio dos dados).

A proposta se apoia na Base Nacional Comum Curricular, que elege a equivalência e a proporcionalidade como ideias fundamentais da Álgebra (BRASIL, 2018, p. 270), e nas habilidades EF08MA08, EF08MA12, EF08MA13, EF08MA24 e EF08MA25.

---

## Conteúdo do repositório

```
├── softwares/
│   ├── balanca-da-igualdade/
│   │   ├── balanca_v2.py
│   │   └── imagens/
│   └── geocenso-geral/
│       ├── geocenso_geral.py
│       └── imagens/
├── trabalhos/
│   ├── Atividade 1 - Confecção de Material Didático.pdf
│   ├── Atividade 2 - Pesquisa sobre o Projeto Político-Pedagógico.pdf
│   ├── Atividade 3 - Pesquisa com participante do PPP.pdf
│   ├── Atividade 4 - Criação e implementação de propostas de ensino.pdf
│   └── Relatório Final.pdf                      (após 12/12/2026)
├── planejamento/
│   ├── Roteiro das aulas - equilíbrio (Balança e GeoCenso).pdf
│   └── Proposta - O equilíbrio como eixo.pdf
└── README.md
```

| Trabalho | Descrição |
|---|---|
| Atividade 1: Confecção de Material Didático | Diagnóstico do princípio de equivalência, plano de aula e primeira versão do software *A Balança da Igualdade* |
| Atividade 2: Pesquisa sobre o Projeto Político-Pedagógico | Análise do PPP da escola-campo |
| Atividade 3: Pesquisa com participante do PPP | Entrevista com a professora regente |
| Atividade 4: Criação e implementação de propostas de ensino | Reflexão sobre o ensino de Álgebra e Tratamento da Informação, propostas, oficina com a professora supervisora e planejamento das aulas |
| Relatório Final | Síntese do estágio e resultados da aplicação das aulas *(em elaboração)* |

---

## Softwares

Os dois programas foram escritos em **Python 3** e usam apenas a biblioteca padrão (`tkinter`). Eles funcionam **sem internet** e foram pensados para a aplicação coletiva com notebook e projetor, já que a escola não tem laboratório de informática. O software não substitui o quadro: em cada aula, ocupa cerca de dez minutos, e o restante é feito no quadro e no caderno.

### A Balança da Igualdade (versão 2)

A equação `ax + b = c` aparece como uma balança de dois pratos: os quadrados são o **x** e os círculos são as **unidades**.

- Quando a operação é aplicada a **apenas um dos lados**, a balança se inclina e a equação aparece com o sinal **≠**.
- Quando a mesma operação é feita **do outro lado**, o equilíbrio volta.
- No fim, o programa verifica a solução na equação original ("Confere?").
- O professor ou o aluno pode digitar a própria equação.

![Balança da Igualdade](softwares/balanca-da-igualdade/imagens/balanca_v2.png)

### GeoCenso Geral

Versão ampliada do GeoCenso, desenvolvido no Módulo Interdisciplinar de Formação MIF218, para pesquisas **numéricas** com a turma.

- O professor define o título, a pergunta, a unidade e a faixa de valores.
- A turma insere as respostas, e o programa mostra **moda, média, mediana e amplitude** numa reta.
- O apoio da reta pode ser arrastado até o ponto em que ela se equilibra. Esse ponto coincide com a **média**, e o rodapé compara as distâncias à esquerda e à direita.
- O botão **"E se?"** acrescenta um valor extremo para comparar a média e a mediana.
- O programa monta a tabela de **classes** com o histograma.
- Os dados podem ser salvos em CSV.

![GeoCenso Geral](softwares/geocenso-geral/imagens/geocenso_geral.png)

### Como executar

Com o Python 3 instalado:

```bash
python balanca_v2.py
python geocenso_geral.py
```

No Linux, o `tkinter` pode precisar ser instalado antes:

```bash
sudo apt install python3-tk
```

Para gerar um executável no Windows, que dispensa a instalação do Python no computador da escola:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "Balanca da Igualdade" balanca_v2.py
pyinstaller --onefile --windowed --name "GeoCenso Geral" geocenso_geral.py
```

O executável fica na pasta `dist/`. Os executáveis prontos podem ser baixados na aba **Releases** deste repositório.

---

## Como citar

PAZ, Joanderson Rodrigues. **Estágio Supervisionado de Ensino III**: o equilíbrio como eixo. Ipatinga: UFOP, 2026. Repositório digital. Disponível em: https://github.com/joandersonrpaz/estagio-supervisionado-iii-ufop. Acesso em: dd mmm. 2026.

---

## Referências

BRASIL. Ministério da Educação. **Base Nacional Comum Curricular**. Brasília, DF: MEC, 2018.

SCREMIN, Greice; RIGHI, Flávia Pereira. Ensino de álgebra no ensino fundamental: uma revisão histórica dos PCN à BNCC. **Ensino em Re-Vista**, Uberlândia, v. 27, n. 2, p. 409-433, maio/ago. 2020.

TONINI, Adriana Maria. **Guia do estágio supervisionado de ensino**: licenciatura em matemática. Ouro Preto: UFOP, 2012.

---

## Licença

Os códigos estão disponíveis sob a licença **MIT**. Os textos e as imagens estão sob a licença **CC BY 4.0**: podem ser usados e adaptados desde que o autor seja citado.

Por respeito à privacidade, **não há fotos de alunos** neste repositório. As fotos de sala, quando houver, mostram apenas as telas, os materiais e o professor.
