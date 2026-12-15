{{- define "app.name" -}}
{{- .Release.Name | trunc 48 | trimSuffix "-" -}}
{{- end -}}
{{- define "app.containerSecurity" -}}
runAsNonRoot: true
allowPrivilegeEscalation: false
readOnlyRootFilesystem: true
capabilities:
  drop: ["ALL"]
{{- end -}}
