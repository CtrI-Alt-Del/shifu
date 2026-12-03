---
title: SHIFU-137 — faixa de idade, aceite da Política de privacidade e consentimento do responsável no servidor
status: implemented
revision: 3
source:
  type: issue
  ref: https://joaogoliveiragarcia.atlassian.net/browse/SHIFU-137
scope:
  - Identity
  - Communication
  - Composition
  - packages/email
  - Web (BFF e cadastro)
last_updated_at: 2026-12-03
---

# Objective

Spec completa da SHIFU-137. O servidor passa a aplicar RP-13 e RP-14 do PRD de
Identity. O cadastro registra a faixa de idade e o aceite da Política de
privacidade. Quem declara ter menos de 12 anos é recusado sem deixar dados. Uma
conta de 12 a 17 anos só se torna ativa depois que um responsável autoriza o uso
por um link enviado ao e-mail dele. O responsável pode recusar ou revogar depois,
e isso encerra a conta conforme RP-09.

Hoje o formulário de cadastro da SHIFU-134 coleta a faixa e o aceite, mas descarta
os dois antes de chamar o servidor. O servidor recusa campos extras no cadastro,
conhece só três situações de conta (aguardando confirmação, ativa e excluída) e
não possui nenhum conceito de responsável.

Modo **complete**. A entrega mexe no bloqueio de acesso, no encerramento
coordenado da SHIFU-98, em migração de dados, em links de uso único com limites de
envio, em jobs assíncronos e em três novas mensagens de Communication.

# Scope

| Área / ator | Incluído | Excluído ou adiado |
| --- | --- | --- |
| Usuário no cadastro | Faixa de idade e aceite obrigatórios no servidor; recusa de menores de 12 anos sem guardar dados; registro da faixa, da data e da versão aceita; contas antigas sem esses campos continuam válidas. | Data de nascimento, comprovação de idade, alteração da faixa pelo usuário. |
| Adolescente (12–17) | Situação "aguardando o responsável" após confirmar o e-mail; acesso restrito por pending handle; consulta da situação; envio, reenvio e correção do e-mail do responsável com intervalo e limite. | Telas de espera, autorização e revogação (SHIFU-134). |
| Responsável sem conta | Consulta pública do link; autorizar com declaração; recusar; revogar pelo link do e-mail de confirmação. | Conta ou painel do responsável; acesso dele aos dados do adolescente; comprovação de parentesco. |
| Sistema | Expiração em 30 dias sem autorização; encerramento por recusa ou revogação pelo fluxo da SHIFU-98; campos novos na cópia dos dados; eliminação dos dados do responsável. | Mudança no prazo de 7 dias de RP-08 para contas aguardando confirmação. |
| Communication | Três novos tipos: pedido de autorização, confirmação da autorização com link de revogação e aviso de encerramento; eliminação do aviso após a entrega ou em até 24 horas. | Outros canais ou tipos. |
| Web | Envio da faixa e da versão aceita pelo formulário, BFF e serviço REST; constante única da versão da política; BFF reconhece o acesso "guardian-pending" e mantém o adolescente na tela pendente existente. | Texto e telas específicos do responsável (SHIFU-134). |

Classificação dos requisitos do PRD de Identity:

- **full no servidor:** RP-13, RP-14.
- **partial:** RP-01 (campos novos do cadastro), RP-02 (desvio da confirmação para o
  adolescente), RP-03 (entrada da conta aguardando o responsável), RP-07 (bloqueio
  da nova situação), RP-08 (prazo de 30 dias), RP-09 (encerramento por recusa ou
  revogação), RP-10 (só contratos de servidor), RP-11 (campos novos na cópia).
- **deferred para SHIFU-134:** experiência visual de RP-13, RP-14 e RP-10.

Classificação do PRD de Communication: RP-02 e RP-07 **partial** (os três tipos
novos e a exceção do aviso de encerramento); RP-05 **partial** (repetição rara do aviso
de encerramento, descrito em Communication); RP-01, RP-03, RP-04 e RP-06
reaproveitados sem mudança.

Sem Design Contract: nenhuma tela é desenhada nesta entrega.

# Behavior Contract

| ID | RP/JN/source coverage | Observable required behavior |
| --- | --- | --- |
| RF-01 | Identity RP-01, RP-13; JN-13 | O cadastro exige `age_range` (`adult`, `teen` ou `child`), `privacy_policy_accepted = true` e `privacy_policy_version`. Ausência ou valor fora do domínio é erro de validação sem efeito. |
| RF-02 | Identity RP-13; JN-13 | `age_range = child` é recusado com `registration_age_not_allowed`, mesmo sem a tela, antes de qualquer escrita, envio de e-mail, evento ou registro de log com dados da tentativa. |
| RF-03 | Identity RP-13 | Versão diferente da versão vigente do servidor é recusada com `privacy_policy_outdated`, sem efeito. |
| RF-04 | Identity RP-13 | A conta criada guarda só a faixa (`adult` ou `teen`), a data do aceite e a versão aceita. Não guarda idade exata. Nenhum endpoint permite alterar a faixa. |
| RF-05 | Identity RP-13 | Contas criadas antes desta entrega continuam válidas sem faixa nem aceite. Entrada, acesso e demais fluxos não mudam para elas. |
| RF-06 | Identity RP-02, RP-14, RP-07 | Confirmar o e-mail de uma conta `teen` a leva para `awaiting-guardian` com o resultado `awaiting-guardian`. A conta não fica ativa, não emite `identity/account.activated` e não acessa nenhuma área protegida. Conta `adult` ou antiga segue ativando como hoje. |
| RF-07 | Identity RP-03, RP-14 | A entrada de uma conta `awaiting-guardian` devolve o acesso `guardian-pending` com pending handle. Esse acesso só permite consultar a situação do consentimento, enviar, reenviar ou corrigir o e-mail do responsável e sair. |
| RF-08 | Identity RP-14; JN-15 | O pedido ao responsável recusa um e-mail igual ao do adolescente, sem diferenciar maiúsculas de minúsculas, com `guardian_email_matches_account`. |
| RF-09 | Identity RP-14; JN-15 | Cada envio emite um link de autorização válido por 7 dias e de uso único e invalida os links anteriores. Entre envios aceitos há pelo menos 60 segundos. Cada conta faz no máximo 5 envios aceitos em qualquer janela de 24 horas. Envios concorrentes da mesma conta não ultrapassam esses limites. |
| RF-10 | Identity RP-14 | A consulta pública de um link de autorização válido devolve só o nome de exibição e o e-mail do adolescente. Links expirados, usados e inválidos têm resultados distintos (`expired`, `used`, `invalid`) e não devolvem dados da conta. |
| RF-11 | Identity RP-14; JN-15 | Autorizar exige a declaração de responsável legal com 18 anos ou mais. A autorização usa o link, ativa a conta, emite `identity/account.activated` e registra o e-mail do responsável, a data e hora e a versão vigente da política. O responsável recebe o e-mail de confirmação com um link de revogação válido enquanto a conta existir. Se esse e-mail não puder ser enfileirado, o sistema repete a cada 15 minutos até a fila aceitá-lo ou a conta ser encerrada. |
| RF-12 | Identity RP-14, RP-09; JN-15, JN-16 | Recusar (link de autorização) ou revogar (link de revogação) exige confirmação explícita, encerra a conta pelo encerramento da SHIFU-98 com o motivo `guardian-refused` ou `guardian-revoked`, bloqueia todos os acessos na hora e agenda a eliminação em até 24 horas. O encerramento remove os links da conta: repetir a ação com o mesmo link devolve `invalid` sem novo efeito. |
| RF-13 | Identity RP-14; Communication RP-02, RP-07 | Na recusa ou revogação, o adolescente recebe o aviso de encerramento. O aviso não fica associado à conta. Seus dados pessoais são eliminados quando a entrega termina ou em até 24 horas após o encerramento, o que ocorrer primeiro. Nenhum envio começa depois desse prazo, mesmo após indisponibilidade. A eliminação antes do prazo depende das varreduras rodarem no horário; se o sistema ficar indisponível, a primeira execução bem-sucedida elimina o que venceu. Uma falha ao enfileirar é repetida até 30 minutos antes do prazo. Em falhas raras o aviso pode chegar mais de uma vez (limite aceito, descrito em Communication). |
| RF-14 | Identity RP-14, RP-08; JN-15 | Uma conta `awaiting-guardian` sem autorização 30 dias depois da criação deixa a experiência ativa: acessos e links pendentes deixam de funcionar, o registro do responsável é removido e o e-mail fica livre para novo cadastro. |
| RF-15 | Identity RP-14 | O consentimento não dá ao responsável nenhum acesso aos dados nem à conta do adolescente. Os endpoints do responsável só devolvem o que RF-10 e RF-11 definem. |
| RF-16 | Identity RP-11, RP-13, RP-14 | A cópia dos dados inclui a faixa, a data e a versão do aceite e a data e a versão do consentimento. Nunca inclui o e-mail do responsável. |
| RF-17 | Identity RP-09, RP-13, RP-14 | O encerramento da conta, por qualquer motivo, apaga a faixa, o aceite, o registro do responsável e seus links nos prazos de RP-09. |
| RF-18 | Communication RP-02; Identity RP-14 | Os três novos tipos de mensagem aceitam só os dados definidos para eles e são compostos em pt-BR. Os links e tokens não aparecem em logs. |
| RF-19 | Identity RP-01, RP-03, RP-14 | O formulário de cadastro envia a faixa e a versão exibida até o servidor. O BFF trata `guardian-pending` como acesso restrito e leva o adolescente à tela pendente existente. |

| ID | RF coverage | Given | When | Then | Checks |
| --- | --- | --- | --- | --- | --- |
| CA-01 | RF-01 | Payload sem `age_range`, sem aceite, com aceite `false`, com faixa desconhecida ou sem versão | `POST /identity/registrations` | 422 `invalid_input`, como no cadastro atual; nenhuma linha em `identity_accounts`, nenhum token, evento ou comunicação | CI-01, CI-05 |
| CA-02 | RF-02 | Payload válido com `age_range = child` | Cadastro chamado direto no servidor | 422 `registration_age_not_allowed`; tabelas de conta, token, evento e comunicação continuam vazias; nenhum repositório é chamado | CI-01, CI-05 |
| CA-03 | RF-03 | Payload válido com versão diferente da vigente | Cadastro | 409 `privacy_policy_outdated`; nenhum efeito | CI-01, CI-05 |
| CA-04 | RF-04 | Payload válido `adult` ou `teen` com a versão vigente | Cadastro | 202 como hoje; a conta guarda faixa, data do aceite igual ao relógio injetado e versão; nenhum campo de idade exata existe | CI-01, CI-05 |
| CA-05 | RF-05 | Conta antiga ativa e conta antiga pendente sem faixa nem aceite | Entrada, confirmação e acesso protegido | Comportamento atual preservado; a confirmação ativa a conta | CI-02, CI-05 |
| CA-06 | RF-06 | Conta `teen` aguardando confirmação | Confirmar com link válido | Resultado `awaiting-guardian`; situação `awaiting-guardian`; sem `identity/account.activated`; sem perfil de Gamification; token Bearer da conta é recusado nas áreas protegidas | CI-02, CI-05, CI-06 |
| CA-07 | RF-06 | Conta `adult` aguardando confirmação | Confirmar | Resultado `activated` como hoje | CI-02, CI-05 |
| CA-08 | RF-07 | Conta `awaiting-guardian` | `POST /identity/sign-in` | Acesso `guardian-pending` com pending handle; nenhum endpoint protegido aceita a conta; o handle aceita só os endpoints do adolescente | CI-02, CI-05 |
| CA-09 | RF-08 | Adolescente com e-mail `Ana@x.com` | Pedido com `ana@X.COM` | 422 `guardian_email_matches_account`; nenhum link, linha de consentimento ou comunicação | CI-03, CI-05 |
| CA-10 | RF-09 | Último envio aceito há 59 s / 60 s | Novo pedido | 59 s: `cooldown` com segundos restantes e sem efeito; 60 s: `sent` com novo link e links anteriores invalidados | CI-03, CI-05 |
| CA-11 | RF-09 | 5 envios aceitos nas últimas 24 h / o mais antigo saiu da janela | 6º pedido | Com 5 na janela: `limit-reached` sem efeito; com 4 na janela: `sent` | CI-03, CI-05 |
| CA-12 | RF-09 | Dois pedidos simultâneos da mesma conta elegível | Ambos chegam juntos | Exatamente um `sent`; o outro `cooldown`; um único link pendente | CI-05 |
| CA-13 | RF-09 | Pedido com e-mail diferente do atual | Correção | Linha de consentimento passa a ter o novo e-mail; links anteriores invalidados com cancelamento da mensagem anterior | CI-03, CI-05 |
| CA-14 | RF-10 | Link válido, expirado (7 dias), usado, invalidado e inexistente | Consulta pública | Válido: nome e e-mail do adolescente; demais: `expired`, `used`, `invalid`, `invalid` sem dados | CI-03, CI-05 |
| CA-15 | RF-11 | Link válido; declaração ausente ou `false` | Autorizar | Sem declaração: erro de validação sem efeito; com declaração: `authorized`, conta ativa, `access_version` incrementado, evento de ativação, consentimento com e-mail, data e versão, hash do link de revogação, link usado | CI-03, CI-05 |
| CA-16 | RF-11 | Autorização registrada | Após o commit | Comunicação `guardian-authorization-confirmation` enfileirada ao e-mail do responsável com URL de revogação | CI-03, CI-05, CI-07 |
| CA-17 | RF-12, RF-13 | Link de autorização válido / conta ativa com link de revogação | Recusar / revogar com confirmação | Conta `deleted` com o motivo correspondente, anonimizada, consentimento e links removidos, erasure com participantes da SHIFU-98, evento de erasure, aviso enfileirado; acesso anterior recusado | CI-04, CI-05 |
| CA-18 | RF-12 | Ação já concluída | Repetir com o mesmo link | `invalid`; nenhuma nova erasure, evento ou aviso | CI-04, CI-05 |
| CA-19 | RF-12 | Recibo de efeito externo não resolvido | Revogar | Erro recuperável igual ao da SHIFU-98; conta continua ativa; link continua válido | CI-04 |
| CA-20 | RF-13 | Falha ao enfileirar o aviso depois do commit | Varredura de erasure | Nova tentativa até aceitar; a cópia cifrada é apagada ao aceitar. Quando faltam 30 minutos ou menos para `due_at`, a varredura apaga, na mesma execução, todas as cópias nessa condição, sem nova tentativa | CI-04, CI-08 |
| CA-21 | RF-13 | Aviso entregue, falho de forma definitiva ou a 30 minutos ou menos do prazo de 24 h após o encerramento, mesmo que a mensagem tenha sido criada horas depois dele | Fim da entrega / varredura a cada 15 minutos | Mensagem e tentativas apagadas antes do prazo; entrega não é iniciada nem reagendada para depois dele | CI-06, CI-07 |
| CA-22 | RF-14 | Conta `awaiting-guardian` criada há 30 dias + 1 s / 29 dias | Execução da expiração | A primeira expira com motivo `guardian-consent-expired`, links expirados, consentimento removido e e-mail livre; a segunda permanece | CI-02, CI-08 |
| CA-23 | RF-15 | Qualquer endpoint do responsável | Chamadas com links válidos | Respostas sem dados além de nome e e-mail do adolescente; nenhum token ou sessão emitido ao responsável | CI-05 |
| CA-24 | RF-16 | Conta `teen` ativa com consentimento / conta antiga | Exportar dados | Planilha com faixa, aceite e consentimento (data e versão); célula vazia para conta antiga; o e-mail do responsável não aparece em nenhuma folha | CI-02, CI-05 |
| CA-25 | RF-17 | Conta com faixa, aceite e consentimento | Encerramento por exclusão, recusa, revogação ou expiração | Faixa, aceite, consentimento e links apagados na transação de encerramento | CI-02, CI-04, CI-05 |
| CA-26 | RF-18 | Pedido de comunicação com dados faltando ou extras para cada novo tipo | Enfileirar | Rejeitado sem envio; pedido válido renderiza o modelo pt-BR gerado | CI-06, CI-07 |
| CA-27 | RF-19 | Formulário preenchido com `teen` e aceite | Enviar cadastro | Requisição ao servidor contém `age_range = teen`, `privacy_policy_accepted = true` e a versão da constante | CI-09, VM-01 |
| CA-28 | RF-19 | Conta `awaiting-guardian` | Entrada e confirmação pelo BFF | O BFF cria o contexto pendente e redireciona para `/pending-confirmation`, sem criar sessão protegida | CI-09, VM-01 |
| CA-29 | RF-11 | Autorização registrada e fila indisponível | Autorizar e, depois, varredura de 15 minutos | A autorização é mantida; a varredura enfileira a mesma confirmação, com o mesmo link, e apaga a cópia cifrada ao aceitar; falha repetida preserva a cópia; encerramento remove a cópia; nunca há duas mensagens | CI-03, CI-05, CI-08 |

Cobertura de isolamento: todo endpoint do adolescente resolve a conta só pelo
handle e todo endpoint do responsável só pelo hash do link. Nenhum identificador de
conta chega do cliente. Persistência, concorrência, falha e recuperação estão nos
CA-12, CA-19, CA-20, CA-21 e CA-29. Acessibilidade de tela não se aplica a esta entrega.

# Technical Contract

## Architecture Mapping

Dono: Identity. Communication compõe e entrega as mensagens. A composição de
aplicação liga os dois. Rules: [Python](../../../rules/python-conventions-rules.md),
[Core](../../../rules/core-layer-rules.md), [REST](../../../rules/rest-layer-rules.md),
[Database](../../../rules/database-layer-rules.md),
[Messaging](../../../rules/messaging-layer-rules.md),
[Provider](../../../rules/provision-layer-rules.md),
[Server App](../../../rules/server-app-layer-rules.md),
[Email Package](../../../rules/email-package-rules.md),
[Use Case Testing](../../../rules/use-case-testing-rules.md),
[Controller Testing](../../../rules/controllers-testing-rules.md),
[Jobs Testing](../../../rules/jobs-testing-rules.md),
[TypeScript](../../../rules/typescript-conventions-rules.md),
[UI Layer](../../../rules/ui-layer-rules.md),
[Widget Testing](../../../rules/widget-testing-rules.md).

| Action | Boundary | Element / Path | Required change |
| --- | --- | --- | --- |
| Create | Identity domain | `AccountAgeRange`, `GuardianConsentStatus`, `GuardianLinkResultStatus` em `identity/core/domain/enums/` | Valores controlados da faixa guardada, do consentimento e dos resultados públicos de link. |
| Modify | Identity domain | `AccountStatus`, `AccountAccess`, `AccountDeletionReason`, `AccountActionTokenType`, `AccountConfirmationResultStatus` | Novos valores `awaiting-guardian`, `guardian-pending`, `guardian-refused`, `guardian-revoked`, `guardian-consent-expired`, `guardian-authorization`. |
| Modify | Identity domain | `Account` em `identity/core/domain/entities/account.py` | Campos da faixa e do aceite; transições `confirm`, `authorize_by_guardian`, `close_by_guardian`, `expire`; `anonymize` limpa faixa e aceite. |
| Create | Identity domain | `GuardianConsent` em `entities/guardian_consent.py` | Entidade por conta com e-mail do responsável, situação, datas, versão e hash da revogação. |
| Create | Identity domain | Erros `RegistrationAgeNotAllowedError`, `PrivacyPolicyOutdatedError`, `GuardianEmailMatchesAccountError`, `GuardianConsentNotAllowedError` | Falhas esperadas com mensagens seguras em pt-BR. |
| Modify | Identity domain | `AccountRegistration` | Recebe faixa declarada, aceite e versão. |
| Create | Identity domain | `GuardianConsentRequest`, `GuardianConsentRequestResult`, `GuardianConsentStatusResult`, `GuardianLinkResolution`, `GuardianDecision`, `GuardianDecisionResult` em `structures/` (um arquivo por estrutura) | Entradas e saídas dos novos casos de uso. |
| Create | Identity ports | `GuardianConsentsRepository`, `GuardianConsentDeliveryGateway` | Persistência do consentimento e pedido das três mensagens. |
| Modify | Identity ports | `AccountsRepository`, `AccountActionTokensRepository`, `AccountErasureRepository`, `IdentityDatabaseRepositories` | Bloqueio de linha da conta, contagem de links por janela, seleção de expiração aos 30 dias, dados cifrados do aviso na erasure, grupo `guardian_consents`. |
| Create | Identity ports and provider | `GuardianConfirmationSealProvider` e `FernetGuardianConfirmationSealProvider` | Cifra a confirmação ainda não enfileirada, com a mesma chave do aviso de encerramento. |
| Create | Identity use cases | `GuardianConfirmationDispatch` em `guardian_confirmation_dispatch.py` e `RequeuePendingGuardianConfirmationsUseCase` | Enfileira a confirmação após o commit e repete pela varredura (CA-29). |
| Modify | Identity composition | `IdentityPipe` em `identity/pipes/identity_pipe.py` | Injeta o novo provider de cifra no caso de uso de autorização; o registrador de jobs faz o mesmo na varredura. |
| Modify | Identity job | `SweepAccountErasuresJob` e `IdentityInngestMessaging` | Passos duráveis numerados `requeue_guardian_confirmations_page_N`, um por página, depois de `requeue_pending_erasures`. |
| Modify | Identity use cases | `RegisterAccountUseCase`, `ConfirmAccountUseCase`, `SignInUseCase`, `SignInWithPendingContextUseCase`, `VerifyPendingConfirmationContextUseCase`, `ExpireUnconfirmedAccountsUseCase`, `ExportAccountDataUseCase`, `RequeuePendingAccountErasuresUseCase`, `DeleteAccountUseCase` | Regras de RF-01 a RF-07, RF-14, RF-16, RF-17 e reaproveitamento do encerramento. |
| Create | Identity use cases | `account_closure.py` com `AccountClosure` | Passos de encerramento extraídos de `DeleteAccountUseCase` sem mudança de comportamento. |
| Create | Identity use cases | `GetGuardianConsentStatusUseCase`, `RequestGuardianConsentUseCase`, `ResolveGuardianAuthorizationLinkUseCase`, `AuthorizeGuardianConsentUseCase`, `RefuseGuardianConsentUseCase`, `ResolveGuardianRevocationLinkUseCase`, `RevokeGuardianConsentUseCase` | RF-07 a RF-15. |
| Create | Identity provider | `ClosureNoticeSealProvider` (porta) e `FernetClosureNoticeSealProvider` em `identity/providers/security/fernet_closure_notice_seal_provider.py` | Cifra e decifra o envelope do aviso; chave em configuração própria. |
| Modify | Identity persistence | `AccountModel`, `AccountMapper`, `AccountErasureModel`, `IdentityDatabase` | Novas colunas e restrições; grupo de repositórios ampliado. |
| Create | Identity persistence | `GuardianConsentModel`, `GuardianConsentMapper`, `SqlalchemyGuardianConsentsRepository` | Tabela `identity_guardian_consents`. |
| Create | Migration | Revisão Alembic gerada por `uv run poe db:migrate "add guardian consent"` e revisada | Colunas, tabela, restrições e downgrade documentado. |
| Create | Migration | Segunda revisão, `uv run poe db:migrate "add guardian revocation link envelope"` | Coluna `revocation_link_envelope` e seu check. A primeira revisão já foi aplicada em banco local e não é reescrita. |
| Modify | Identity provider | `SqlalchemyAccountActivityProvider` | `communication.email.send` aceita também `awaiting-guardian`. |
| Modify | Identity provider | `OpenpyxlAccountDataWorkbookProvider` | Títulos pt-BR dos novos campos da folha Conta. |
| Modify | Identity REST | `RegisterAccountController`, `ConfirmAccountController`, `SignInController`, `IdentityRouter` | Contratos ampliados e registro das rotas novas. |
| Create | Identity REST | Sete controllers `*_guardian_*_controller.py` | Endpoints da seção REST. |
| Modify | REST errors | `AppErrorHandler` em `shifu/rest/handlers/app_error_handler.py` | Mapeia os erros novos e inclui as rotas novas em `_IDENTITY_PUBLIC_PATHS`. |
| Create | REST examples | `apps/server/rest-client/identity/guardian-consents.rest` | Exemplos sem segredo de todos os endpoints novos. |
| Modify | Communication domain | `CommunicationType`, `CommunicationRequest`, `MessageTemplateValues` (se faltar campo) | Três tipos com validação própria; aviso sem `account_id` nem token, com `erasure_id`. |
| Modify | Communication use cases | `DeliverCommunicationUseCase` | Ao estado terminal de um aviso de encerramento, apaga mensagem e tentativas. |
| Create | Communication use case e job | `PurgeExpiredClosureNoticesUseCase`, `PurgeExpiredClosureNoticesJob` | Varredura a cada 15 minutos que apaga, em lotes limitados, avisos cujo prazo vence nos próximos 30 minutos. |
| Modify | Communication persistence | `CommunicationsRepository` (porta) e `SqlalchemyCommunicationsRepository` | Novo `find_ids_by_type_expiring_before(type, before, limit) -> set[str]`. A remoção usa os existentes `CommunicationsRepository.remove_many_by_ids` e `DeliveryAttemptsRepository.remove_many_by_communication_ids`. |
| Modify | Settings | `shared/constants/environment.py` e `apps/server/.env.example` | Nova configuração `closure_notice_seal_key`, usada pelo aviso de encerramento e pela confirmação pendente ao responsável (env `SHIFU_CLOSURE_NOTICE_SEAL_KEY`), chave Fernet obrigatória; ausente ou inválida falha na inicialização em todos os ambientes, sem valor padrão; `.env.example` documenta como gerar a chave local. |
| Create | Identity domain | `DeliveryQueueStatus` em `enums/delivery_queue_status.py` e `DeliveryQueueResult` no arquivo do gateway | Resultado `queued` / `delivery-unavailable` das três entregas. |
| Modify | Communication registry | `CommunicationInngestMessaging.register_jobs` | Registra o novo job. |
| Modify | Communication provider | `GeneratedEmailMessageRenderer` | Nomes, placeholders e valores dos três modelos. |
| Create | Generated templates | `communication/providers/email/template/generated/{guardian-authorization-request,guardian-authorization-confirmation,account-closure-notice}.{html,manifest.json}` | Saída do `pnpm --dir packages/email build`, versionada como as existentes. |
| Create | Email package | Três modelos em `packages/email/templates/identity/` | Componentes, assuntos e helpers de render. |
| Modify | Email package | `templates/index.ts`, `scripts/build-templates.ts` | Exportação e definição de placeholders. |
| Create | Composition | `GuardianConsentDeliveryWorkflow` em `composition/guardian_consent_delivery_workflow.py` | Implementa o gateway com `QueueCommunicationUseCase`; monta as URLs com `confirmation_action_origin`. |
| Modify | Composition | `FastAPIApp` em `shifu/app.py` | Injeta gateway, repositórios e casos de uso novos. |
| Create | Web constant | `PRIVACY_POLICY_VERSION` em `apps/web/src/ui/identity/constants/privacy-policy.ts` | Fonte única da versão exibida e enviada. |
| Modify | Web | `privacy-policy-page/index.tsx`, `register-page/use-register-page.ts`, `cookie-session-auth-provider.ts`, `better-auth/better-auth-provider.ts`, `rest/services/identity-service.ts` | Envio dos campos e tratamento de `guardian-pending`. |

### Expected file tree

```text
apps/server/src/shifu/
├── identity/
│   ├── core/
│   │   ├── domain/
│   │   │   ├── entities/
│   │   │   │   ├── account.py                                   [M]
│   │   │   │   └── guardian_consent.py                          [N]
│   │   │   ├── enums/
│   │   │   │   ├── delivery_queue_status.py                     [N]
│   │   │   │   ├── account_access.py                            [M]
│   │   │   │   ├── account_action_token_type.py                 [M]
│   │   │   │   ├── account_age_range.py                         [N]
│   │   │   │   ├── account_confirmation_result_status.py        [M]
│   │   │   │   ├── account_deletion_reason.py                   [M]
│   │   │   │   ├── account_status.py                            [M]
│   │   │   │   ├── guardian_consent_status.py                   [N]
│   │   │   │   └── guardian_link_result_status.py               [N]
│   │   │   ├── errors/
│   │   │   │   ├── guardian_consent_not_allowed_error.py        [N]
│   │   │   │   ├── guardian_email_matches_account_error.py      [N]
│   │   │   │   ├── privacy_policy_outdated_error.py             [N]
│   │   │   │   └── registration_age_not_allowed_error.py        [N]
│   │   │   └── structures/
│   │   │       ├── account_registration.py                      [M]
│   │   │       ├── guardian_consent_request.py                  [N]
│   │   │       ├── guardian_consent_request_result.py           [N]
│   │   │       ├── guardian_consent_status_result.py            [N]
│   │   │       ├── guardian_decision.py                         [N]
│   │   │       ├── guardian_decision_result.py                  [N]
│   │   │       └── guardian_link_resolution.py                  [N]
│   │   ├── interfaces/
│   │   │   ├── closure_notice_seal_provider.py                  [N]
│   │   │   ├── guardian_confirmation_seal_provider.py           [N]
│   │   │   ├── guardian_consent_delivery_gateway.py             [N]
│   │   │   ├── guardian_consents_repository.py                  [N]
│   │   │   └── identity_database.py                             [M]
│   │   └── use_cases/
│   │       ├── account_closure.py                               [N]
│   │       ├── authorize_guardian_consent_use_case.py           [N]
│   │       ├── confirm_account_use_case.py                      [M]
│   │       ├── delete_account_use_case.py                       [M]
│   │       ├── expire_unconfirmed_accounts_use_case.py          [M]
│   │       ├── export_account_data_use_case.py                  [M]
│   │       ├── get_guardian_consent_status_use_case.py          [N]
│   │       ├── guardian_confirmation_dispatch.py                [N]
│   │       ├── refuse_guardian_consent_use_case.py              [N]
│   │       ├── register_account_use_case.py                     [M]
│   │       ├── request_guardian_consent_use_case.py             [N]
│   │       ├── requeue_pending_account_erasures_use_case.py     [M]
│   │       ├── requeue_pending_guardian_confirmations_use_case.py [N]
│   │       ├── resolve_guardian_authorization_link_use_case.py  [N]
│   │       ├── resolve_guardian_revocation_link_use_case.py     [N]
│   │       ├── revoke_guardian_consent_use_case.py              [N]
│   │       ├── sign_in_use_case.py                              [M]
│   │       ├── sign_in_with_pending_context_use_case.py         [M]
│   │       └── verify_pending_confirmation_context_use_case.py  [M]
│   ├── database/sqlalchemy/
│   │   ├── identity_database.py                                 [M]
│   │   ├── mappers/
│   │   │   ├── account_mapper.py                                [M]
│   │   │   └── guardian_consent_mapper.py                       [N]
│   │   ├── models/
│   │   │   ├── account_erasure_model.py                         [M]
│   │   │   ├── account_model.py                                 [M]
│   │   │   └── guardian_consent_model.py                        [N]
│   │   └── repositories/
│   │       ├── account_action_tokens_repository.py              [M]
│   │       ├── account_erasure_repository.py                    [M]
│   │       ├── accounts_repository.py                           [M]
│   │       └── guardian_consents_repository.py                  [N]
│   ├── providers/
│   │   ├── security/fernet_closure_notice_seal_provider.py      [N]
│   │   ├── security/fernet_guardian_confirmation_seal_provider.py [N]
│   │   ├── account_activity/sqlalchemy_account_activity_provider.py      [M]
│   │   └── account_data_export/openpyxl_account_data_workbook_provider.py [M]
│   ├── messaging/inngest/
│   │   ├── identity_inngest_messaging.py                    [M]
│   │   └── jobs/sweep_account_erasures_job.py               [M]
│   ├── pipes/identity_pipe.py                               [M]
│   └── rest/
│       ├── controllers/
│       │   ├── authorize_guardian_consent_controller.py         [N]
│       │   ├── confirm_account_controller.py                    [M]
│       │   ├── get_guardian_consent_status_controller.py        [N]
│       │   ├── refuse_guardian_consent_controller.py            [N]
│       │   ├── register_account_controller.py                   [M]
│       │   ├── request_guardian_consent_controller.py           [N]
│       │   ├── resolve_guardian_authorization_link_controller.py [N]
│       │   ├── resolve_guardian_revocation_link_controller.py   [N]
│       │   ├── revoke_guardian_consent_controller.py            [N]
│       │   └── sign_in_controller.py                            [M]
│       └── router.py                                            [M]
├── communication/
│   ├── core/
│   │   ├── domain/enums/communication_type.py                   [M]
│   │   ├── domain/structures/communication_request.py           [M]
│   │   └── use_cases/
│   │       ├── deliver_communication_use_case.py                [M]
│   │       └── purge_expired_closure_notices_use_case.py        [N]
│   ├── core/interfaces/communications_repository.py             [M]
│   ├── database/sqlalchemy/repositories/communications_repository.py [M]
│   ├── messaging/inngest/
│   │   ├── communication_inngest_messaging.py                   [M]
│   │   └── jobs/purge_expired_closure_notices_job.py            [N]
│   └── providers/email/template/
│       ├── generated_email_message_renderer.py                  [M]
│       └── generated/
│           ├── account-closure-notice.html                      [N, gerado]
│           ├── account-closure-notice.manifest.json             [N, gerado]
│           ├── guardian-authorization-confirmation.html         [N, gerado]
│           ├── guardian-authorization-confirmation.manifest.json [N, gerado]
│           ├── guardian-authorization-request.html              [N, gerado]
│           └── guardian-authorization-request.manifest.json     [N, gerado]
├── composition/guardian_consent_delivery_workflow.py            [N]
├── fakers/identity/entities/
│   ├── account_faker.py                                         [M]
│   └── guardian_consent_faker.py                                [N]
├── rest/handlers/app_error_handler.py                           [M]
├── shared/constants/environment.py                              [M]
└── app.py                                                       [M]
apps/server/.env.example                                         [M]
apps/server/migrations/versions/<revisão gerada>_add_guardian_consent.py [N, gerado]
apps/server/migrations/versions/<revisão gerada>_add_guardian_revocation_link_envelope.py [N, gerado]
apps/server/rest-client/identity/guardian-consents.rest          [N]
apps/server/tests/
├── identity/core/use_cases/
│   ├── test_authorize_guardian_consent_use_case.py              [N]
│   ├── test_confirm_account_use_case.py                         [M]
│   ├── test_delete_account_use_case.py                          [M]
│   ├── test_expire_unconfirmed_accounts_use_case.py             [M]
│   ├── test_export_account_data_use_case.py                     [M]
│   ├── test_get_guardian_consent_status_use_case.py             [N]
│   ├── test_refuse_guardian_consent_use_case.py                 [N]
│   ├── test_register_account_use_case.py                        [M]
│   ├── test_request_guardian_consent_use_case.py                [N]
│   ├── test_requeue_pending_account_erasures_use_case.py        [M]
│   ├── test_requeue_pending_guardian_confirmations_use_case.py  [N]
│   ├── test_resolve_guardian_authorization_link_use_case.py     [N]
│   ├── test_resolve_guardian_revocation_link_use_case.py        [N]
│   ├── test_revoke_guardian_consent_use_case.py                 [N]
│   ├── test_sign_in_use_case.py                                 [N]
│   ├── test_sign_in_with_pending_context_use_case.py            [M]
│   └── test_verify_pending_confirmation_context_use_case.py     [M]
├── identity/server/controllers/
│   ├── test_authorize_guardian_consent_controller.py            [N]
│   ├── test_confirm_account_controller.py                       [M]
│   ├── test_export_account_data_controller.py                   [M]
│   ├── test_get_guardian_consent_status_controller.py           [N]
│   ├── test_refuse_guardian_consent_controller.py               [N]
│   ├── test_register_account_controller.py                      [M]
│   ├── test_request_guardian_consent_controller.py              [N]
│   ├── test_resolve_guardian_authorization_link_controller.py   [N]
│   ├── test_resolve_guardian_revocation_link_controller.py      [N]
│   ├── test_revoke_guardian_consent_controller.py               [N]
│   └── test_sign_in_controller.py                               [M]
├── communication/core/use_cases/
│   ├── test_deliver_communication_use_case.py                   [M]
│   ├── test_purge_expired_closure_notices_use_case.py           [N]
│   └── test_queue_communication_use_case.py                     [M]
└── messaging/inngest/jobs/
    ├── communication/test_deliver_communication_job.py          [M]
    ├── communication/test_purge_expired_closure_notices_job.py  [N]
    ├── identity/test_expire_unconfirmed_accounts_job.py         [M]
    └── identity/test_sweep_account_erasure_job.py               [M]
packages/email/
├── scripts/build-templates.ts                                   [M]
└── templates/
    ├── index.ts                                                 [M]
    └── identity/
        ├── account-closure-notice-email.tsx                     [N]
        ├── guardian-authorization-confirmation-email.tsx        [N]
        └── guardian-authorization-request-email.tsx             [N]
apps/web/
├── src/
│   ├── provision/auth/
│   │   ├── better-auth/better-auth-provider.ts                  [M]
│   │   └── cookie-session-auth-provider.ts                      [M]
│   ├── rest/services/identity-service.ts                        [M]
│   └── ui/identity/
│       ├── constants/privacy-policy.ts                          [N]
│       └── widgets/pages/
│           ├── privacy-policy-page/index.tsx                    [M]
│           └── register-page/
│               ├── use-register-page.ts                         [M]
│               └── tests/
│                   ├── register-page.test.tsx                   [M]
│                   └── use-register-page.test.ts                [M]
└── tests/identity/
    ├── register-confirmation-auth-api.test.ts                   [M]
    ├── register-page.test.ts                                    [M]
    └── sign-in-auth-api.test.ts                                 [M]
```

`test_sign_in_use_case.py` é criado no layout por módulo. O teste legado em
`tests/core/identity/use_cases/` não é ampliado, conforme Use Case Testing Rules.
Nenhum widget novo nasce aqui; a página de cadastro e o hook existentes mudam só o
payload enviado.

### Conceitos novos

**Faixa de idade da conta.** `AccountAgeRange` guarda só `adult` ou `teen`. O
valor `child` existe apenas no contrato de transporte do cadastro para que o
servidor possa recusá-lo com uma resposta própria; ele nunca vira estado de domínio.
`None` identifica conta anterior a RP-13.

**Versão vigente da política.** `RegisterAccountUseCase.CURRENT_PRIVACY_POLICY_VERSION:
ClassVar[str] = '1.1'` e o mesmo valor em `PRIVACY_POLICY_VERSION` no web. O
cliente envia a versão que exibiu. O servidor aceita só a vigente e grava a sua
constante. `AuthorizeGuardianConsentUseCase` usa a mesma constante para a versão do
consentimento. Trocar a versão exige mudar as duas constantes na mesma entrega.

**Situação "aguardando o responsável".** Estado entre a confirmação do e-mail e a
autorização. Como `Account.accepts_access` só aceita `active`, nenhuma área
protegida aceita a conta. A conta age apenas pelo pending handle, igual a uma conta
aguardando confirmação.

```python
class AccountStatus(StrEnum):
    PENDING_CONFIRMATION = 'pending-confirmation'
    AWAITING_GUARDIAN = 'awaiting-guardian'
    ACTIVE = 'active'
    DELETED = 'deleted'


class AccountAccess(StrEnum):
    ACTIVATION_ONLY = 'activation-only'
    GUARDIAN_PENDING = 'guardian-pending'
    PROTECTED = 'protected'


class AccountAgeRange(StrEnum):
    ADULT = 'adult'
    TEEN = 'teen'
```

Transições de `Account` (trecho; membros não citados ficam como estão):

```python
@entity
class Account:
    # campos existentes...
    age_range: AccountAgeRange | None = None
    privacy_policy_accepted_at: datetime | None = None
    privacy_policy_version: str | None = None

    def confirm(self, confirmed_at: datetime) -> None:
        """pending-confirmation -> active (adult ou conta antiga)
        ou -> awaiting-guardian (teen). access_version sobe nos dois casos."""

    def authorize_by_guardian(self, authorized_at: datetime) -> None:
        """awaiting-guardian -> active; incrementa access_version."""

    def close_by_guardian(
        self, closed_at: datetime, reason: AccountDeletionReason
    ) -> None:
        """awaiting-guardian ou active -> deleted com guardian-refused/guardian-revoked."""

    def expire(self, expired_at: datetime) -> None:
        """pending-confirmation -> deleted (unconfirmed-account-expired) ou
        awaiting-guardian -> deleted (guardian-consent-expired)."""

    def anonymize(self, replacement_email: str, updated_at: datetime) -> None:
        """Comportamento atual + limpa age_range e os campos do aceite."""
```

**Consentimento do responsável.** Uma linha por conta adolescente, criada no
primeiro pedido. Guarda o e-mail atual do responsável, a situação
`requested`/`authorized`, a data do pedido, a data e a versão da autorização e o
hash do link de revogação. Enquanto a fila não aceitar o e-mail de confirmação, guarda também a cópia cifrada dele. É apagada no encerramento e na expiração. Os links de
autorização ficam na tabela de links existente com o tipo `guardian-authorization`,
herdando hash, uso único, invalidação e cancelamento da mensagem anterior. O link de
revogação não expira: é válido enquanto a linha existir.

```python
@entity
class GuardianConsent:
    id: str                      # igual ao account_id
    account_id: str
    guardian_email: EmailAddress
    status: GuardianConsentStatus  # requested | authorized
    requested_at: datetime
    updated_at: datetime
    authorized_at: datetime | None = None
    policy_version: str | None = None
    revocation_token_hash: str | None = None
    revocation_link_envelope: str | None = None  # só em authorized

    @classmethod
    def create(cls, account_id: str, guardian_email: str, requested_at: datetime) -> 'GuardianConsent': ...
    def change_guardian_email(self, guardian_email: str, changed_at: datetime) -> None: ...
    def authorize(
        self,
        authorized_at: datetime,
        policy_version: str,
        revocation_token_hash: str,
        revocation_link_envelope: str,
    ) -> None: ...
```

Portas novas:

```python
class GuardianConsentsRepository(Protocol):
    def find_by_account_id(self, account_id: str) -> GuardianConsent | None: ...
    def find_by_revocation_token_hash(self, token_hash: str) -> GuardianConsent | None: ...
    def add(self, consent: GuardianConsent) -> None: ...
    def update(self, consent: GuardianConsent) -> None: ...
    def remove_by_account_id(self, account_id: str) -> None: ...
    def find_many_with_pending_confirmation(
        self, after_account_id: str | None, limit: int
    ) -> list[GuardianConsent]:
        """Pending copies ordered by account ID, strictly after the cursor."""
        ...
    def clear_revocation_link_envelope(self, account_id: str) -> None: ...


class GuardianConfirmationSealProvider(Protocol):
    def seal(self, communication_id: str, revocation_token: str, display_name: str) -> str: ...
    def open(self, envelope: str) -> tuple[str, str, str]: ...


class GuardianConsentDeliveryGateway(Protocol):
    def queue_authorization_request(self, request: GuardianAuthorizationDelivery) -> DeliveryQueueResult: ...
    def queue_authorization_confirmation(self, request: GuardianConfirmationDelivery) -> DeliveryQueueResult: ...
    def queue_closure_notice(self, request: AccountClosureNoticeDelivery) -> DeliveryQueueResult: ...
```

As três estruturas de entrega ficam no arquivo do gateway, seguindo o padrão de
`confirmation_delivery_gateway.py`. `DeliveryQueueResult` informa `queued` ou
`delivery-unavailable` sem lançar erro. `AccountClosureNoticeDelivery` ganha
`expires_at: datetime`, igual ao `due_at` da erasure. Acréscimos às portas existentes:
`AccountsRepository.find_by_id_for_update`,
`AccountsRepository.find_many_awaiting_guardian_created_before`,
`AccountActionTokensRepository.count_issued_since(account_id, type, since)` e
`AccountErasureRepository.set_closure_notice / find_many_with_pending_closure_notice /
clear_closure_notice`.

**Encerramento compartilhado.** `AccountClosure.close(repositories, account,
closed_at, erasure_id, reason)` contém exatamente os passos atuais de
`DeleteAccountUseCase` depois da validação de senha: recusa com recibo não
resolvido, transição, anonimização, limpeza de recibos, eventos e links,
revogação de capacidades, criação da erasure com os mesmos participantes e evento
`AccountErasureRequestedEvent`. Acrescenta a remoção do consentimento. É chamado
dentro de `identity_database.account_closure_transaction(account_id)` pelo caso de
uso dono. `DeleteAccountUseCase` mantém seu contrato público. Os casos de uso do
responsável geram o `erasure_id` com `IdentifierProvider`.

**Aviso de encerramento durável.** Na mesma transação, `AccountClosure` grava na
erasure o nome e o e-mail do adolescente cifrados pela nova porta de Identity
`ClosureNoticeSealProvider` (`seal(name, email) -> str`, `open(envelope) ->
tuple[str, str]`), em `identity/core/interfaces/closure_notice_seal_provider.py`.
A implementação `FernetClosureNoticeSealProvider` fica em
`identity/providers/security/` e recebe da composição uma chave própria de
configuração. Depois do commit o caso de uso
pede o aviso pelo gateway. Se aceito, apaga a cópia. Se falhar, a varredura de
erasure a cada 15 minutos (`RequeuePendingAccountErasuresUseCase`) tenta de novo e
apaga a cópia mesmo sem sucesso quando faltam 30 minutos ou menos para o `due_at`
(`due_at <= agora + margem`), sem nova tentativa. A margem é
`ClosureNoticeDispatch.DEADLINE_MARGIN = timedelta(minutes=30)`: dois intervalos,
para que uma execução perdida não estoure o prazo. A varredura apaga todas as cópias
dentro da margem numa única operação de conjunto,
`AccountErasureRepository.clear_closure_notices_due_until(cutoff) -> int`; só
depois tenta um lote de 100 das demais, ordenadas por `due_at`. Todo pedido de aviso leva `expires_at = due_at`. Limite aceito:
sem execução bem-sucedida da varredura (aplicação ou Inngest indisponíveis), a cópia
e o aviso podem passar do prazo e são apagados na primeira execução seguinte; nenhum
envio começa depois do prazo. Um aviso ainda não enviado a 30 minutos do prazo pode
ser apagado sem entrega.

**Confirmação durável ao responsável.** O link de revogação só existe em claro na
autorização; o banco guarda o hash. Por isso a transação da autorização grava em
`revocation_link_envelope` a cópia cifrada de três valores: o ID da comunicação, o
token de revogação e o nome de exibição. Depois do commit,
`GuardianConfirmationDispatch.execute(account_id, guardian_email, envelope)` abre,
enfileira e, se a fila aceitar, apaga a cópia. Nunca lança erro. Como o ID e os
valores são os mesmos em toda repetição, Communication devolve a mensagem já
existente em vez de criar outra. `RequeuePendingGuardianConfirmationsUseCase` roda
depois do primeiro passo da varredura de 15 minutos.
`execute(after_account_id: str | None) -> str | None` trata uma página de até 100
pendentes por `account_id` crescente e devolve o cursor da próxima, ou `None`. O job
executa um passo durável numerado por página até o cursor acabar, de modo que cada
execução percorre todas as pendentes; uma falha não impede as seguintes. Repete sem prazo enquanto o consentimento existir. Uma
cópia que não puder ser aberta permanece até o encerramento, sem bloquear as outras.
Se o primeiro passo da varredura esgotar as tentativas, este passo fica para a
execução seguinte. O encerramento apaga a linha e, com ela, a cópia.
Exemplo: a fila falha às 10:00; a varredura das 10:15 envia o mesmo link.
Limite aceito: depois que a fila aceita a mensagem, valem só as tentativas de
entrega de Communication; uma falha definitiva de entrega não gera outro link.

### REST

Todos os endpoints exigem `IdentityPipe.require_bff`, usam POST e entram em
`_IDENTITY_PUBLIC_PATHS`. Erros esperados passam pelo `AppErrorHandler`.

Cadastro (`POST /identity/registrations`, 202, resposta inalterada):

```python
class Request(BaseModel):
    model_config = ConfigDict(extra='forbid')
    display_name: str
    email: str
    password: str
    age_range: Literal['adult', 'teen', 'child']
    privacy_policy_accepted: Literal[True]
    privacy_policy_version: str = Field(min_length=1, max_length=16)
```

Erros novos: `RegistrationAgeNotAllowedError` → 422 `registration_age_not_allowed`;
`PrivacyPolicyOutdatedError` → 409 `privacy_policy_outdated`;
`GuardianEmailMatchesAccountError` → 422 `guardian_email_matches_account`;
`GuardianConsentNotAllowedError` → 409 `guardian_consent_not_allowed` (handle de
conta fora de `awaiting-guardian`).

Confirmação (`POST /identity/email-confirmations`): `result` ganha
`awaiting-guardian`, com `profile` e `access_version` como em `activated`.

Entrada (`POST /identity/sign-in`): `access` ganha `guardian-pending`, sempre com
`pending_handle`.

Novos:

| Rota | Request | Response 200 |
| --- | --- | --- |
| `/identity/guardian-consents/status` | `{pending_handle}` | `{state: 'not-requested' \| 'sent' \| 'cooldown', guardian_email: str \| None, retry_after_seconds: int, sends_remaining: int}` |
| `/identity/guardian-consents/requests` | `{pending_handle, guardian_email}` | `{result: 'sent' \| 'cooldown' \| 'limit-reached' \| 'delivery-unavailable', retry_after_seconds: int}` |
| `/identity/guardian-consents/authorization-links/resolve` | `{token}` | `{result: 'valid', display_name, email} \| {result: 'expired' \| 'used' \| 'invalid'}` |
| `/identity/guardian-consents/authorizations` | `{token, declares_legal_guardian_adult: Literal[True]}` | `{result: 'authorized' \| 'expired' \| 'used' \| 'invalid'}` |
| `/identity/guardian-consents/refusals` | `{token, confirmed: Literal[True]}` | `{result: 'refused' \| 'expired' \| 'used' \| 'invalid'}` |
| `/identity/guardian-consents/revocation-links/resolve` | `{token}` | `{result: 'valid', display_name} \| {result: 'invalid'}` |
| `/identity/guardian-consents/revocations` | `{token, confirmed: Literal[True]}` | `{result: 'revoked' \| 'invalid'}` |

`token` segue o padrão atual `^[A-Za-z0-9_-]{43}$`. Handle desconhecido devolve a
mesma resposta genérica usada hoje pelos endpoints pendentes. Conta já encerrada
leva qualquer link a `invalid`. `delivery-unavailable` mantém o link válido e conta
como envio aceito.

### Persistência e migração

- `identity_accounts`: `age_range VARCHAR(16) NULL` com check `IN ('adult','teen')`;
  `privacy_policy_accepted_at TIMESTAMPTZ NULL`; `privacy_policy_version
  VARCHAR(16) NULL`; check `ck_identity_accounts_privacy_acceptance` exigindo os
  três nulos ou os três preenchidos. `status` e `deletion_reason` aceitam os novos
  valores sem mudar o tipo.
- `identity_guardian_consents`: `account_id VARCHAR(26) PK` com FK para
  `identity_accounts` em cascata; `guardian_email VARCHAR(320) NOT NULL`; `status
  VARCHAR(16) NOT NULL` com check; `requested_at`, `updated_at` NOT NULL;
  `authorized_at`, `policy_version`, `revocation_token_hash` nulos juntos enquanto
  `requested` e preenchidos juntos quando `authorized`; índice único parcial em
  `revocation_token_hash`; `revocation_link_envelope TEXT NULL`, com check que só o
  permite em `authorized`. A coluna entra pela segunda revisão; o downgrade dela descarta confirmações
  ainda pendentes. Avisos enfileirados em banco local pela revisão 1 não têm
  `expires_at` e a varredura nova não os alcança; nada da revisão 1 foi publicado.
- `identity_account_erasures`: `closure_notice_envelope TEXT NULL` com o pacote
  cifrado (nome e e-mail). Apagado ao enfileirar ou antes do `due_at`.
- `communication_messages`: o aviso usa as colunas existentes (`account_id` já é
  nulo, como no `account-erasure-alert`). Nenhuma mudança de esquema em
  Communication.
- Nenhum dado existente é alterado. O downgrade remove o que foi criado e falha com
  mensagem clara se houver conta `awaiting-guardian` ou com faixa preenchida.
- Locks: pedidos e decisões leem a conta com `SELECT ... FOR UPDATE` na transação
  Identity. Decisões que encerram usam o gate exclusivo da SHIFU-98, adquirido antes
  do lock de linha, respeitando a ordem global de bloqueio daquela Spec.

### Communication

| Tipo | Destinatário | Dados | Vínculo |
| --- | --- | --- | --- |
| `guardian-authorization-request` | e-mail do responsável | `action_url`, `expires_at`, `display_name` do adolescente | `account_id`, `identity_action_token_id` |
| `guardian-authorization-confirmation` | e-mail do responsável | `action_url` de revogação, `display_name` | `account_id`, sem token de ação |
| `account-closure-notice` | e-mail do adolescente | `display_name`; `expires_at` obrigatório, 24 h após o encerramento | sem `account_id` nem token; `idempotency_key = 'account-closure-notice:<erasure_id>'` |

O vínculo com a erasure é a chave de idempotência existente de
`CommunicationRequest`, sem coluna nova. Enquanto a mensagem existir, reenfileirar
pela varredura não cria um segundo aviso (RP-05): o `QueueCommunicationUseCase`
devolve a mensagem existente para a mesma chave.

**Limite aceito do aviso repetido.** A mensagem é apagada quando a entrega termina,
e com ela a chave. O adolescente pode receber o aviso mais de uma vez quando a fila
aceita o aviso, a cópia cifrada continua em Identity (a remoção falhou ou o processo
parou antes dela) e a entrega termina antes de uma nova tentativa. Isso pode se
repetir a cada varredura enquanto a cópia não for removida; a margem de 30 minutos
antes do prazo encerra as tentativas quando a remoção volta a funcionar. Uma
varredura simultânea ao envio imediato pode produzir o mesmo efeito. É uma exceção
a RP-05 do PRD de Communication, que pede no máximo um envio efetivo. Evitá-la
exigiria guardar uma marca do aviso depois da entrega, o que fica fora desta
entrega.

URLs: `{origin}/guardian-consent?token=…` e `{origin}/guardian-consent/revoke?token=…`,
com `origin = settings.confirmation_action_origin`. As rotas web pertencem à
SHIFU-134. O pedido de autorização é cancelado pelo evento existente
`identity.action-token-cancelled` quando o link é invalidado. A remoção por conta
na erasure já apaga as duas primeiras mensagens. O aviso de encerramento é apagado
por `DeliverCommunicationUseCase` ao chegar a um estado terminal e, em último caso,
por `PurgeExpiredClosureNoticesJob` (`FUNCTION_ID =
'communication-purge-expired-closure-notices'`,
`_CRON: ClassVar[str] = '*/15 * * * *'`, retries 3). O `expires_at` do aviso faz a
entrega existente recusar tentativas a partir do prazo e não reagendar para depois
dele. Cada passo durável apaga no máximo `MAX_BATCH_SIZE` avisos cujo `expires_at`
é menor ou igual a agora + 30 minutos (`expires_at <= before`, inclusive os já
vencidos), e o job repete passos numerados até um
lote vir vazio. A data de criação da mensagem não entra na regra. A varredura é
idempotente.

### Web

- `PRIVACY_POLICY_VERSION = '1.1'` em `ui/identity/constants/privacy-policy.ts`; a
  página da política usa a constante nos dois pontos onde hoje repete o texto.
- `use-register-page.ts` envia `ageRange` (`adult` ou `teen`; `child` já é
  bloqueado na tela) e `privacyPolicyVersion`. `RegisterAccountInput`, o schema
  Zod `registerBody` do BFF e `identityService.registerAccount` carregam
  `age_range`, `privacy_policy_accepted: true` e `privacy_policy_version`.
- `confirmEmail` do BFF: `awaiting-guardian` mantém o contexto pendente se ele
  combinar com a conta e responde `{result: 'awaiting-guardian', redirectTo:
  ROUTES.pendingConfirmation}`; sem contexto, redireciona para a entrada.
- `signInIdentity`: `guardian-pending` segue o mesmo ramo de `activation-only`.
- Lacuna aceita até a SHIFU-134: a tela pendente ainda fala de confirmar o e-mail,
  informa a uma conta aguardando o responsável que o link não pôde ser entregue, e o
  reenvio dela não produz efeito.

## Runtime Flow

```mermaid
sequenceDiagram
  participant W as Web/BFF
  participant I as Identity
  participant DB as PostgreSQL
  participant C as Communication
  W->>I: POST /registrations (faixa, aceite, versão)
  alt faixa child ou versão antiga
    I-->>W: 422 / 409 sem efeito
  else válido
    I->>DB: conta pending-confirmation + faixa + aceite
    I->>C: confirmação de e-mail (fluxo atual)
  end
  W->>I: POST /email-confirmations
  I->>DB: teen → awaiting-guardian (sem evento de ativação)
  I-->>W: awaiting-guardian + pending handle válido
  W->>I: POST /guardian-consents/requests (handle, e-mail)
  I->>DB: lock da conta, limites, invalida links, novo link 7 d, consentimento
  I->>C: guardian-authorization-request (após commit)
  W->>I: POST /guardian-consents/authorizations (token, declaração)
  I->>DB: usa link, consentimento authorized, conta active, evento de ativação
  I->>C: guardian-authorization-confirmation com link de revogação
  alt fila aceitou
    I->>DB: apaga a cópia cifrada
  else falhou
    I->>C: varredura de 15 min repete com o mesmo ID e link
  end
```

```mermaid
sequenceDiagram
  participant W as BFF
  participant I as Identity
  participant DB as PostgreSQL
  participant S as Varredura de erasure
  participant C as Communication
  W->>I: POST /refusals ou /revocations (token, confirmed)
  I->>DB: gate exclusivo + lock; AccountClosure; envelope cifrado do aviso; evento de erasure
  I->>C: account-closure-notice (após commit)
  alt aceito
    I->>DB: apaga envelope
  else falhou
    S->>I: a cada 15 min
    I->>C: nova tentativa; apaga envelope ao aceitar ou a 30 min do prazo
  end
  C->>C: apaga o aviso no estado terminal ou antes do prazo de 24 h do encerramento
```

Garantias:

- Autorização do ator: o adolescente é identificado só pelo handle; o responsável
  só pelo hash do link. Nenhum endpoint aceita `account_id` do cliente.
- Recusa de `child`, versão antiga, e-mail igual e limites acontecem antes de
  qualquer escrita.
- A ativação pelo responsável e o evento ficam na mesma transação. O e-mail de
  confirmação sai depois do commit e sua falha não desfaz o consentimento. Antes
  da fila aceitar, Identity repete (CA-29); depois, Communication repete conforme
  RP-04.
- Uma decisão por link: o primeiro commit usa o link; o concorrente relê e devolve
  `used`, ou `invalid` quando a decisão vencedora encerrou a conta.
- A expiração de 30 dias usa o fan-out horário existente
  (`identity-fan-out-unconfirmed-account-expiry`) e o job por conta existente; a
  seleção ganha o segundo critério e o caso de uso por conta escolhe a transição
  pela situação atual.
- Telemetria e logs não recebem e-mail, nome, token, URL nem o corpo do cadastro.

# Verification Contract

## Shared setup

- Servidor: `apps/server`, `uv sync` feito. Testes de caso de uso não usam
  infraestrutura. Testes de controller usam o PostgreSQL Testcontainer da fixture
  `tests/fixtures/postgres_fixture.py` com Alembic head e a fixture de cliente em
  `tests/conftest.py`; o segredo do BFF vem da configuração de teste existente.
- Contas: `AccountFaker` com overrides de `status`, `age_range` e datas;
  `GuardianConsentFaker` novo. Links criados pelos casos de uso ou pelo faker de
  token existente. Relógio e IDs injetados com valores fixos.
- Jobs: `tests/fixtures/inngest_fixture.py` com Inngest e PostgreSQL descartáveis,
  `SHIFU_RUN_REAL_INNGEST_TESTS=1`. Não usa o Inngest do Docker Compose.
- Web: `pnpm install` na raiz. Vitest com mocks do contexto de auth existentes.
  Playwright API tests com a configuração atual de `apps/web`.
- E-mail: entrega pelo provedor fake/SMTP já usado nos testes de Communication.
- Isolamento: cada teste limpa as tabelas pelas fixtures existentes. Nenhum
  comando reinicia ou semeia dados compartilhados.

## Automated

### CI-01 — Cadastro com faixa, aceite e versão

**Criteria:** CA-01, CA-02, CA-03, CA-04

**Expected result:** recusas sem chamada a repositório, gateway ou evento; conta
válida com faixa, data e versão.

**Setup / inputs:** cada campo ausente; `age_range` em `adult`, `teen`, `child`,
`unknown`; aceite `true`/`false`; versão vigente e `1.0`.

**Proof:** `tests/identity/core/use_cases/test_register_account_use_case.py`
(modificado).

```bash
cd apps/server && uv run pytest tests/identity/core/use_cases/test_register_account_use_case.py
```

**Passing condition:** todos os cenários executados e verdes; recusas verificam
`assert_not_called` em repositórios, gateway e eventos.

### CI-02 — Situação da conta, entrada, expiração, encerramento e cópia

**Criteria:** CA-05, CA-06, CA-07, CA-08, CA-22, CA-24, CA-25

**Expected result:** transições por faixa, acesso `guardian-pending`, seleção de 30
dias e 7 dias com limites de 1 segundo, campos novos na exportação, limpeza na
anonimização.

**Proof:** em `tests/identity/core/use_cases/`:
`test_confirm_account_use_case.py`, `test_sign_in_use_case.py` (novo),
`test_sign_in_with_pending_context_use_case.py`,
`test_verify_pending_confirmation_context_use_case.py`,
`test_expire_unconfirmed_accounts_use_case.py`,
`test_export_account_data_use_case.py`, `test_delete_account_use_case.py`.

```bash
cd apps/server && uv run pytest tests/identity/core/use_cases/test_confirm_account_use_case.py tests/identity/core/use_cases/test_sign_in_use_case.py tests/identity/core/use_cases/test_sign_in_with_pending_context_use_case.py tests/identity/core/use_cases/test_verify_pending_confirmation_context_use_case.py tests/identity/core/use_cases/test_expire_unconfirmed_accounts_use_case.py tests/identity/core/use_cases/test_export_account_data_use_case.py tests/identity/core/use_cases/test_delete_account_use_case.py
```

**Passing condition:** todos verdes; os testes atuais de exclusão continuam
passando sem alteração de asserção, provando que a extração do encerramento não
mudou comportamento.

### CI-03 — Pedido, consulta e autorização do responsável

**Criteria:** CA-09, CA-10, CA-11, CA-13, CA-14, CA-15, CA-16, CA-29

**Expected result:** e-mail igual recusado; limites em 59/60 s e 5/6 envios; links
nos cinco estados; autorização com e sem declaração; gateway chamado só após
sucesso; falha da fila preserva a cópia cifrada, a repetição usa o mesmo ID e o
mesmo link e apaga a cópia ao aceitar. Uma página cheia que falha sempre ainda devolve o
cursor, e a página seguinte é enfileirada.

**Proof (planejado):** `test_get_guardian_consent_status_use_case.py`,
`test_request_guardian_consent_use_case.py`,
`test_resolve_guardian_authorization_link_use_case.py`,
`test_authorize_guardian_consent_use_case.py` e
`test_requeue_pending_guardian_confirmations_use_case.py` em
`tests/identity/core/use_cases/`.

```bash
cd apps/server && uv run pytest tests/identity/core/use_cases/test_get_guardian_consent_status_use_case.py tests/identity/core/use_cases/test_request_guardian_consent_use_case.py tests/identity/core/use_cases/test_resolve_guardian_authorization_link_use_case.py tests/identity/core/use_cases/test_authorize_guardian_consent_use_case.py tests/identity/core/use_cases/test_requeue_pending_guardian_confirmations_use_case.py
```

**Passing condition:** todos verdes, com payloads completos dos eventos e das
entregas verificados.

### CI-04 — Recusa, revogação e aviso de encerramento

**Criteria:** CA-17, CA-18, CA-19, CA-20, CA-25

**Expected result:** encerramento com motivo, envelope gravado, aviso pedido,
repetição sem efeito, recibo pendente bloqueando, varredura reenfileirando e
apagando antes do prazo. A varredura chama a operação de conjunto com `cutoff = agora + 30 min`
antes de tentar o lote restante. O envio imediato e a varredura passam
`expires_at = due_at`.

**Proof:** `test_refuse_guardian_consent_use_case.py`,
`test_resolve_guardian_revocation_link_use_case.py`,
`test_revoke_guardian_consent_use_case.py` (planejados) e
`test_requeue_pending_account_erasures_use_case.py` (modificado), em
`tests/identity/core/use_cases/`.

```bash
cd apps/server && uv run pytest tests/identity/core/use_cases/test_refuse_guardian_consent_use_case.py tests/identity/core/use_cases/test_resolve_guardian_revocation_link_use_case.py tests/identity/core/use_cases/test_revoke_guardian_consent_use_case.py tests/identity/core/use_cases/test_requeue_pending_account_erasures_use_case.py
```

**Passing condition:** todos verdes.

### CI-05 — Endpoints de Identity contra PostgreSQL

**Criteria:** CA-01 a CA-04, CA-05, CA-06, CA-07, CA-08, CA-09 a CA-18, CA-23,
CA-24, CA-25, CA-29

**Expected result:** rotas completas, status, corpos exatos, linhas persistidas e
ausência de linhas nas recusas. Inclui: cadastro `child` sem nenhuma linha em
conta, token, evento ou comunicação; Bearer de conta `awaiting-guardian` recusado
num endpoint protegido existente; jornada completa do adolescente por HTTP;
concorrência de dois pedidos com threads e o mesmo handle (CA-12); duas decisões
simultâneas no mesmo link; exportação sem o e-mail do responsável.

Para CA-29, com uma falha de fila injetada na composição: a autorização é mantida,
a cópia fica gravada e não contém o token em claro; o encerramento por revogação ou
exclusão remove a linha e a cópia.

**Proof:** em `tests/identity/server/controllers/`: modificados
`test_register_account_controller.py`, `test_confirm_account_controller.py`,
`test_sign_in_controller.py`, `test_export_account_data_controller.py`; planejados
os sete `test_*guardian*_controller.py` do file tree.

```bash
cd apps/server && uv run pytest tests/identity/server/controllers/test_register_account_controller.py tests/identity/server/controllers/test_confirm_account_controller.py tests/identity/server/controllers/test_sign_in_controller.py tests/identity/server/controllers/test_export_account_data_controller.py tests/identity/server/controllers/test_get_guardian_consent_status_controller.py tests/identity/server/controllers/test_request_guardian_consent_controller.py tests/identity/server/controllers/test_resolve_guardian_authorization_link_controller.py tests/identity/server/controllers/test_authorize_guardian_consent_controller.py tests/identity/server/controllers/test_refuse_guardian_consent_controller.py tests/identity/server/controllers/test_resolve_guardian_revocation_link_controller.py tests/identity/server/controllers/test_revoke_guardian_consent_controller.py
```

**Passing condition:** todos verdes com Testcontainer real; contagem de testes
registrada; nenhum skip.

### CI-06 — Contrato dos novos tipos de comunicação

**Criteria:** CA-06, CA-21, CA-26

**Expected result:** cada tipo aceita só seus dados; aviso sem `account_id` e com
`expires_at` obrigatório; `awaiting-guardian` pode enviar e-mail; renderização com
os modelos gerados. Um aviso em `expires_at` ou depois nunca é enviado e é apagado.
Uma falha temporária cuja repetição cairia no prazo ou depois não é reagendada, e o
aviso é apagado.

**Proof:** `tests/communication/core/use_cases/test_queue_communication_use_case.py`
e `test_deliver_communication_use_case.py` (modificados) e
`test_purge_expired_closure_notices_use_case.py` (planejado; lotes limitados e
idempotência; prazo contado do encerramento, não da criação).

```bash
cd apps/server && uv run pytest tests/communication/core/use_cases/test_queue_communication_use_case.py tests/communication/core/use_cases/test_deliver_communication_use_case.py tests/communication/core/use_cases/test_purge_expired_closure_notices_use_case.py
```

**Passing condition:** todos verdes.

### CI-07 — Entrega e eliminação do aviso pelo Inngest real

**Criteria:** CA-16, CA-21, CA-26

**Expected result:** os três tipos entregues pelo job registrado; aviso apagado no
estado terminal; a varredura de 15 minutos apaga o aviso cujo prazo vence em 30
minutos ou menos, mesmo recém-criado, e preserva o que vence depois.

**Proof:** `tests/messaging/inngest/jobs/communication/test_deliver_communication_job.py`
(modificado) e `test_purge_expired_closure_notices_job.py` (planejado).

```bash
cd apps/server && SHIFU_RUN_REAL_INNGEST_TESTS=1 uv run pytest tests/messaging/inngest/jobs/communication/test_deliver_communication_job.py tests/messaging/inngest/jobs/communication/test_purge_expired_closure_notices_job.py
```

**Passing condition:** testes executados, sem skip, verdes.

### CI-08 — Expiração de 30 dias e reenfileiramento pela varredura

**Criteria:** CA-20, CA-22, CA-29

**Expected result:** o job por conta expira `awaiting-guardian` com o motivo
correto e remove o consentimento; a varredura de erasure reenfileira o aviso e
apaga o envelope; a mensagem persistida do aviso tem `expires_at` igual ao
`due_at`. O mesmo job registrado reenfileira a confirmação pendente do responsável
e apaga sua cópia. Com um aviso vencendo em 20
minutos e outro fora da margem, o primeiro perde a cópia cifrada sem que nenhuma
mensagem seja criada, e o segundo é enfileirado. Com 101 confirmações pendentes, a
da segunda página é enfileirada. Com a fila já tendo aceitado e a cópia ainda presente, uma nova
execução mantém uma única linha em `communication_messages`, com o mesmo link.

**Proof:** `tests/messaging/inngest/jobs/identity/test_expire_unconfirmed_accounts_job.py`
e `test_sweep_account_erasure_job.py` (modificados).

```bash
cd apps/server && SHIFU_RUN_REAL_INNGEST_TESTS=1 uv run pytest tests/messaging/inngest/jobs/identity/test_expire_unconfirmed_accounts_job.py tests/messaging/inngest/jobs/identity/test_sweep_account_erasure_job.py
```

**Passing condition:** testes executados, sem skip, verdes.

### CI-09 — Cadastro e BFF no web

**Criteria:** CA-27, CA-28

**Expected result:** o hook envia faixa e versão; o BFF repassa os campos ao
serviço; `guardian-pending` e `awaiting-guardian` criam contexto pendente e
redirecionam para `/pending-confirmation`.

**Proof:** `src/ui/identity/widgets/pages/register-page/tests/use-register-page.test.ts`,
`register-page.test.tsx`; Playwright `tests/identity/register-page.test.ts`,
`tests/identity/register-confirmation-auth-api.test.ts`,
`tests/identity/sign-in-auth-api.test.ts` (todos modificados).

```bash
pnpm --filter web exec vitest run src/ui/identity/widgets/pages/register-page/tests/use-register-page.test.ts src/ui/identity/widgets/pages/register-page/tests/register-page.test.tsx
```

```bash
pnpm --filter web exec playwright test tests/identity/register-page.test.ts tests/identity/register-confirmation-auth-api.test.ts tests/identity/sign-in-auth-api.test.ts
```

**Passing condition:** todos verdes com contagem registrada.

### CI-10 — Pacote de e-mail

**Scope:** `packages/email`.

```bash
pnpm --dir packages/email check:code && pnpm --dir packages/email check:types && pnpm --dir packages/email build
```

**Passing condition:** os três comandos verdes; a validação do build aceita os
placeholders, `lang="pt-BR"` e `dir="ltr"`; os arquivos gerados no servidor
coincidem com a saída do build (`git diff --exit-code` sobre a pasta `generated/`
depois do build).

### CI-11 — Tipos, lint, formatação, complexidade, arquitetura e build

**Scope:** servidor e web afetados, conforme
[Tooling](../../../tooling.md#scoped-type-lint-and-complexity-checks).

```bash
cd apps/server && uv run poe check:types && uv run poe check:architecture && uv run ruff check --no-fix <caminhos Python alterados> && uv run ruff format --check <caminhos Python alterados> && uv run poe build
```

```bash
pnpm --filter web check:types && pnpm exec biome check <caminhos web alterados> && pnpm --filter web build
```

```bash
pnpm check:test-integrity
```

**Passing condition:** zero erros e zero avisos. A complexidade é coberta pela
regra C90 do Ruff e pelas regras de complexidade do Biome. Não existe ferramenta de
métricas dedicada: esse item é registrado como indisponível, não como aprovado.

### CI-12 — Migração

**Scope:** as duas revisões Alembic novas.

```bash
docker run -d --rm --name shifu-137-migration -e POSTGRES_PASSWORD=postgres -p 55437:5432 postgres:17
cd apps/server && export DATABASE_URL=postgresql+psycopg://postgres:postgres@127.0.0.1:55437/postgres && uv run alembic upgrade head && uv run alembic downgrade 68a0f6f8da8a && uv run alembic upgrade head
docker stop shifu-137-migration
```

O banco é um contêiner descartável criado só para esta checagem; o
`DATABASE_URL` explícito impede usar o banco compartilhado. A imagem segue a versão
do PostgreSQL do Docker Compose (conferir antes de rodar).

**Passing condition:** subida, descida e nova subida sem erro; checks e índices
presentes conforme a seção de persistência; a falha controlada do downgrade com
conta `teen` existente é verificada uma vez e registrada como evidência.

## Manual

### VM-01 — Jornada real do adolescente até a revogação

**Type:** Manual

**Criteria:** CA-06, CA-08, CA-15, CA-16, CA-17, CA-27, CA-28

**Tool / setup:** serviços do Docker Compose já usados pelo projeto (web, API,
PostgreSQL, Inngest e Mailpit) saudáveis; Playwright CLI em `apps/web`;
`apps/server/rest-client/identity/guardian-consents.rest` com o segredo do BFF
lido do ambiente local, nunca impresso.

**Procedure:**

1. Em `/register`, cadastrar um e-mail novo com "de 12 a 17 anos" e aceite.
2. Abrir o link de confirmação no Mailpit; conferir o redirecionamento para
   `/pending-confirmation`.
3. Pelo `.rest`, pedir o consentimento com o handle do contexto pendente; conferir
   o e-mail ao responsável no Mailpit.
4. Autorizar pelo `.rest` com o token do e-mail; entrar pela tela e chegar à área
   protegida.
5. Revogar pelo `.rest` com o token do e-mail de confirmação; conferir o aviso ao
   adolescente no Mailpit e que a sessão foi encerrada.

**Passing condition:** cada passo com o resultado descrito, sem erro no console,
sem token em log do servidor. Limpar apenas a conta criada; os serviços
compartilhados continuam rodando.

## Visual

Não se aplica. Nenhuma tela muda de desenho nesta entrega; a verificação visual
das telas do responsável pertence à SHIFU-134.

# Documentation Alignment

| Document / authority | Governs | Required update or confirmation | Disposition / dependency |
| --- | --- | --- | --- |
| [Shifu — PRD — Identity](https://joaogoliveiragarcia.atlassian.net/wiki/spaces/Shifu/pages/83001345/Shifu+PRD+Identity), content ID `83001345`, versão 9 (2026-11-25T02:27:01Z), lida por completo em 2026-12-02 | RP-01, RP-02, RP-03, RP-07, RP-08, RP-09, RP-10, RP-11, RP-13, RP-14; JN-13, JN-15, JN-16 | Sem alteração | Reconferir versão na conclusão |
| [Shifu — PRD — Communication](https://joaogoliveiragarcia.atlassian.net/wiki/spaces/Shifu/pages/86114306/Shifu+PRD+Communication), content ID `86114306`, versão 5 (2026-12-02T14:11:13Z), lida por completo após a edição | RP-02, RP-05, RP-07 | Aditivo aprovado pelo usuário em 2026-12-02: três tipos no catálogo e exceção do aviso de encerramento. O rascunho salvo da página está desatualizado e não foi usado | Feito; reconferir versão na conclusão. A exceção a RP-05 desta revisão não está no PRD |
| [SHIFU-137](https://joaogoliveiragarcia.atlassian.net/browse/SHIFU-137) | Escopo da entrega | Escopo web ampliado com o suporte mínimo do BFF (decisão do usuário) | Registrar na Evaluation |
| `documentation/features/identity/account-deletion/spec.md` | Encerramento, gate e erasure | Reaproveitado sem mudança de contrato | Confirmar que CI-02 mantém os testes de exclusão verdes |
| `documentation/modules.md` | Identity e Communication | Communication passa a entregar as mensagens do responsável; texto do módulo cita só confirmação, recuperação e push | Atualizar a frase de Communication na implementação |
| `documentation/architecture.md` | Fronteiras | Sem mudança | — |
| Rule Pack listado em Architecture Mapping | Camadas afetadas | Sem mudança | Revisão independente antes de `ready` |

# Revision History

| Revision | Date | Contract change | Reason / source |
| --- | --- | --- | --- |
| 1 | 2026-12-02 | Contrato inicial | SHIFU-137; decisões Q1 = aditivo no PRD de Communication, Q2 = suporte mínimo no BFF, Q3 = versão enviada pelo web e conferida pelo servidor, Q4 = pending handle, Q5 = tabela de consentimento e novo tipo de link, Q6 = aviso ligado à erasure com envelope cifrado e reenfileiramento |
| 2 | 2026-12-02 | CA-01 passa a `422 invalid_input`; RF-12 e CA-18 passam a `invalid` na repetição; prazo do aviso contado do encerramento, com `expires_at`, varredura de 15 minutos, margem de 30 minutos e limite declarado para indisponibilidade (RF-13, CA-20, CA-21); confirmação ao responsável ganha cópia cifrada e repetição durável (RF-11, CA-29, segunda migração) | Achados ACH-01 a ACH-04 da implementação; as quatro recomendações foram aprovadas pelo usuário em 2026-12-02 |
| 3 | 2026-12-02 | Registra o limite raro de aviso de encerramento repetido, exceção a Communication RP-05; nenhuma mudança de código, esquema ou checker | Achado ACH-16 da revisão de código; limite aceito pelo usuário em 2026-12-02 |
