# Inventário de Ativos (ISO 27001 A.8.1)

| Ativo | Tipo | Localização | Proprietário | Classificação |
|---|---|---|---|---|
| Código-fonte da API | Software | este repositório (`app/`) | Equipa de engenharia | Confidencial |
| Base de dados PostgreSQL (schema `shared`) | Dados | infraestrutura de produção (fora deste repo) | DBA / Equipa de engenharia | Crítico — dados pessoais |
| Schemas `tenant_*` (dados de clínicas parceiras) | Dados | idem | Equipa de engenharia | Crítico — dados comerciais B2B |
| `JWT_SECRET_KEY` | Segredo | gestor de segredos de produção (nunca em repositório) | Equipa de engenharia | Crítico |
| Redis (sessões, rate limiting, filas) | Infraestrutura | infraestrutura de produção | Equipa de engenharia | Alto |
| Imagem Docker publicada | Artefacto de build | GitHub Container Registry / release assets | CI/CD (`release.yml`) | Alto — assinada com cosign |
| SBOM (CycloneDX) | Metadado de segurança | artefactos de CI/release | CI/CD | Informativo |
| Backups de base de dados | Dados | armazenamento de backup (fora deste repo) | DBA | Crítico |
| Chaves PGP de segurança (`security@hemoteravita.pt`) | Segredo | gestor de segredos | Equipa de segurança | Crítico |

Este inventário deve ser revisto a cada trimestre e sempre que um novo
componente de infraestrutura for adicionado.
