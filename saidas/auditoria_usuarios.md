# Auditoria de usuarios.csv (somente leitura)

Base bruta: 64.948 linhas, 12 colunas, 64.948 user_id únicos. Nada foi alterado. Nada foi registrado em decisoes.md (propostas abaixo).

## Conclusão
Os 64.948 NÃO são todos usuários reais independentes: 64.948 − 959 duplicatas − 60 testes = **63.929 contas reais**, igual ao nº de linhas de onboarding.csv.

## Achados que exigem tratamento
| # | Achado | Linhas | Evidência | Proposta |
|---|---|---|---|---|
| 1 | Contas de teste internas | 60 | e-mail @vitaliza.com.br (teste*, qa.*), canal_aquisicao = `interno`. Todas com assinatura "cortesia/ativa" (60 em assinaturas.csv); 0 em pagamentos, uso, onboarding, tickets, feed, amizades, campanha | Remover da análise, junto com as 60 assinaturas |
| 2 | Contas duplicadas (mesmo e-mail, caixa diferente) | 959 pares (959 contas excedentes) | Pares de 2 contas; a cópia tem e-mail com maiúscula, mesmo nascimento/sexo/cidade/canal, cadastro 1 a 199 dias depois (mediana 98). A cópia não tem nenhum registro em nenhuma tabela; o original tem | Remover a cópia (a de e-mail com maiúscula e cadastro posterior). Chave: e-mail em minúsculas |
| 3 | Cadastros posteriores ao corte (30/09/2026) | 119 (até 04/04/2027) | Todos são cópias do item 2, sem nenhum registro | Resolvido pelo item 2 |

## Achados que não removem conta, mas exigem cuidado
| Achado | Linhas | Observação |
|---|---|---|
| data_nascimento = 1900-01-01 | 412 (408 com atividade) | Placeholder. Tratar como nulo |
| data_nascimento em 2031 | 194 (187 com atividade) | Posterior ao cadastro. Tratar como nulo |
| data_nascimento nula | 3.301 | Já informado no inventário |
| Cadastro exatamente às 12:00:00 | 5.283 | Todo 2020–2023 e 684 de 2024: data sem hora real (migração). Não usar hora do dia |
| Cidade com grafias diferentes | 36 valores distintos para 13 cidades | Ex.: Sampa, são paulo, SAO PAULO, S. Paulo, SP. UF está consistente; normalizar por UF |
| sexo | F/Fem/feminino, M/Masc/masculino, 3.142 vazios | Padronizar em F/M/nulo |
| sistema | android/Android, ios/iOS/IOS | Padronizar em minúsculas |
| cep_prefixo | 1.894 nulos, 1.094 com menos de 3 dígitos | Perdeu zeros à esquerda ou é inválido |

## Sem problemas
user_id: formato u_ + 8 hex em 100%, sem duplicatas. E-mail: 0 inválidos, 0 espaços. Nenhuma tabela tem user_id órfão (todos existem em usuarios.csv). Idade no cadastro < 13 só nos 194 de 2031.

## Limites
atividades.parquet não foi lido (pyarrow indisponível na VM). Gmail com pontos/+alias não foi tratado como duplicata (2.196 coincidências de nome, sem evidência de mesma pessoa).
