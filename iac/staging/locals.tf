locals {
  name = "${var.project_name}-${var.environment}"

  common_tags = merge(
    {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "terraform"
    },
    var.additional_tags,
  )

  all_subnet_cidrs = concat(
    var.public_subnet_cidrs,
    var.application_subnet_cidrs,
    var.data_subnet_cidrs,
  )

  is_https_enabled = var.certificate_arn != null

  public_origin = local.is_https_enabled ? "https://${var.hostname}" : "http://${aws_lb.staging.dns_name}"

  # The BFF secret is sent to the API in an authentication header. Staging has
  # no end-to-end TLS path to the API yet, so the URL stays unusable unless the
  # operator explicitly accepts plain HTTP inside the VPC.
  identity_api_url = var.allow_plaintext_bff_transport ? "http://${local.server_discovery_name}:7777" : "https://invalid.invalid"

  app_listener_arn = local.is_https_enabled ? aws_lb_listener.https[0].arn : aws_lb_listener.http.arn

  server_discovery_name = "server.${aws_service_discovery_private_dns_namespace.staging.name}"

  web_secret_keys = [
    "BETTER_AUTH_DATABASE_URL",
    "BETTER_AUTH_SECRET",
    "SHIFU_BFF_SHARED_SECRET",
  ]

  server_required_secret_keys = [
    "DATABASE_URL",
    "AGENTOS_DATABASE_URL",
    "REDIS_URL",
    "INNGEST_EVENT_KEY",
    "INNGEST_SIGNING_KEY",
    "SHIFU_RESEND_API_KEY",
    "SHIFU_RESEND_FROM",
    "SHIFU_BFF_SHARED_SECRET",
    "SHIFU_COMMUNICATION_ENCRYPTION_KEYS",
    "SHIFU_CLOSURE_NOTICE_SEAL_KEY",
    "DIAGNOSTIC_REVISION_HMAC_KEY",
    "SHIFU_WEB_PUSH_VAPID_PRIVATE_KEY",
    "SHIFU_WEB_PUSH_VAPID_PUBLIC_KEY",
    "SHIFU_WEB_PUSH_SUBJECT",
  ]

  # Shared monthly AI quota. Non-secret values, equal for every account.
  server_ai_quota_environment = [
    { name = "AI_QUOTA_MONTHLY_LIMIT_UNITS", value = "1000000" },
    { name = "AI_QUOTA_INPUT_WEIGHT", value = "1" },
    { name = "AI_QUOTA_OUTPUT_WEIGHT", value = "4" },
  ]

  server_secret_keys = var.openrouter_enabled ? concat(
    local.server_required_secret_keys,
    ["OPENROUTER_API_KEY"],
  ) : local.server_required_secret_keys
}

check "subnet_layout" {
  assert {
    condition     = length(local.all_subnet_cidrs) == 6 && length(distinct(local.all_subnet_cidrs)) == 6
    error_message = "The public, application and data tiers must use six distinct subnet CIDRs."
  }

  assert {
    condition = alltrue([
      for cidr in local.all_subnet_cidrs :
      slice(split(".", cidrhost(var.vpc_cidr, 0)), 0, 2) == slice(split(".", cidrhost(cidr, 0)), 0, 2)
    ])
    error_message = "Every subnet must be contained by vpc_cidr."
  }
}
