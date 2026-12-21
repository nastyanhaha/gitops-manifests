output "argocd_release" {
  description = "Installed Helm release"
  value       = helm_release.argocd.name
}
