# SLA Edition Diff: Nov 17, 2026 vs. Dec 1, 2026

Detected **7** service(s) with SLA updates across 25 monitored services:

## Foundry Models
- **exclusions**:
  - Nov 17: `['The Service Credits are only applicable to Foundry Models Sold by Azure. The Developer tier of the Foundry Models service is not covered by this SLA.']`
  - Dec 1: `['The Developer tier of the Foundry Models service is not covered by this SLA.']`

## Foundry Content Safety
- **exclusions**:
  - Nov 17: `['A separate SLA applies to Azure OpenAI Service.']`
  - Dec 1: `['A separate SLA applies to Azure OpenAI Service']`

## Azure AI Gateway SLA and boundaries
- **uptime_commitment_percent**:
  - Nov 17: `None`
  - Dec 1: `99.95`
- **credit_tiers**:
  - Nov 17: `[]`
  - Dec 1: `[{'uptime_below_percent': 99.95, 'credit_percent': 10.0}, {'uptime_below_percent': 99.0, 'credit_percent': 25.0}]`

## App Service
- **exclusions**:
  - Nov 17: `['Service credits are applicable only to fees attributable to your use of Web Apps, Mobile Apps, API Apps or Logic Apps and not to fees attributable to other types of apps available through the App Service.', 'App Service no longer provides any Service Level guarantees, and by extension Service Credits, for performance or availability issues related to workloads running on App Service Environment version 1 and version 2.']`
  - Dec 1: `['only applicable to Web Apps, Mobile Apps, API Apps, or Logic Apps', 'not applicable to App Service Environment version 1 and version 2']`

## Key Vault
- **exclusions**:
  - Nov 17: `['transactions for creating, updating, or deleting key vaults, keys, or secrets']`
  - Dec 1: `['Transactions for creating, updating, or deleting key vaults, keys, or secrets']`

## Azure Firewall
- **uptime_commitment_percent**:
  - Nov 17: `99.99`
  - Dec 1: `99.95`
- **credit_tiers**:
  - Nov 17: `[{'uptime_below_percent': 99.99, 'credit_percent': 10.0}, {'uptime_below_percent': 99.0, 'credit_percent': 25.0}]`
  - Dec 1: `[{'uptime_below_percent': 99.95, 'credit_percent': 10.0}, {'uptime_below_percent': 99.0, 'credit_percent': 25.0}]`

## Storage Accounts
- **uptime_commitment_percent**:
  - Nov 17: `99.9`
  - Dec 1: `99.99`
- **credit_tiers**:
  - Nov 17: `[{'uptime_below_percent': 99.9, 'credit_percent': 10.0}, {'uptime_below_percent': 99.0, 'credit_percent': 25.0}]`
  - Dec 1: `[{'uptime_below_percent': 99.99, 'credit_percent': 10.0}, {'uptime_below_percent': 99.0, 'credit_percent': 25.0}]`
- **exclusions**:
  - Nov 17: `['Excluded Transactions']`
  - Dec 1: `['Pre-authentication failures', 'Authentication failures', 'Attempted transactions for storage accounts over their prescribed quotas', 'Creation or deletion of containers, file shares, tables, or queues', 'Clearing of queues', 'Copying blobs or files between storage accounts', 'Throttled requests', 'Timeouts set lower than Maximum Processing Times', 'Unsuccessful RA-GRS and RA-GZRS read requests not attempted against secondary region', 'Geo-Replication Lag failures']`
