# Janela para gravar a chave do Jev no .env da raiz do projeto.
# A chave vai so para o .env: nada e impresso, copiado ou enviado.
# Uso:  powershell -ExecutionPolicy Bypass -File src\configurar_env.ps1
# (-SomenteFuncoes carrega as funcoes sem abrir a janela, para teste)
param(
    [string]$EnvPath = (Join-Path (Split-Path -Parent $PSScriptRoot) '.env'),
    [switch]$SomenteFuncoes
)

# Troca (ou acrescenta) uma variavel e mantem as demais linhas como estavam.
function Set-EnvVar([string]$Caminho, [string]$Nome, [string]$Valor) {
    $linhas = @()
    if (Test-Path -LiteralPath $Caminho) { $linhas = @([IO.File]::ReadAllLines($Caminho)) }
    $linhas = @($linhas | Where-Object { $_ -notmatch "^\s*$Nome\s*=" })
    $linhas += "$Nome=$Valor"
    [IO.File]::WriteAllLines($Caminho, [string[]]$linhas, (New-Object Text.UTF8Encoding($false)))
}

if ($SomenteFuncoes) { return }

Add-Type -AssemblyName System.Windows.Forms, System.Drawing

$janela = New-Object Windows.Forms.Form
$janela.Text = 'Chave do Jev -> .env'
$janela.ClientSize = New-Object Drawing.Size(460, 230)
$janela.StartPosition = 'CenterScreen'
$janela.FormBorderStyle = 'FixedDialog'
$janela.MaximizeBox = $false
$janela.TopMost = $true

function Add-Rotulo($texto, $y) {
    $r = New-Object Windows.Forms.Label
    $r.Text = $texto; $r.AutoSize = $true
    $r.Location = New-Object Drawing.Point(15, $y)
    $janela.Controls.Add($r)
}

Add-Rotulo 'De onde e a chave?' 15
$provedor = New-Object Windows.Forms.ComboBox
$provedor.DropDownStyle = 'DropDownList'
[void]$provedor.Items.AddRange(@('Cloudflare', 'TypeSafe ou outro servico'))
$provedor.SelectedIndex = 0
$provedor.Location = New-Object Drawing.Point(15, 35); $provedor.Width = 430
$janela.Controls.Add($provedor)

Add-Rotulo 'Chave / token (fica oculta):' 70
$chave = New-Object Windows.Forms.TextBox
$chave.UseSystemPasswordChar = $true
$chave.Location = New-Object Drawing.Point(15, 90); $chave.Width = 430
$janela.Controls.Add($chave)

Add-Rotulo 'Account ID (somente Cloudflare):' 125
$conta = New-Object Windows.Forms.TextBox
$conta.Location = New-Object Drawing.Point(15, 145); $conta.Width = 430
$janela.Controls.Add($conta)
$provedor.Add_SelectedIndexChanged({ $conta.Enabled = ($provedor.SelectedIndex -eq 0) })

$salvar = New-Object Windows.Forms.Button
$salvar.Text = 'Salvar no .env'; $salvar.Width = 130
$salvar.Location = New-Object Drawing.Point(315, 185)
$janela.Controls.Add($salvar)
$janela.AcceptButton = $salvar

$salvar.Add_Click({
    $v = $chave.Text.Trim()
    $id = $conta.Text.Trim()
    $cloudflare = $provedor.SelectedIndex -eq 0
    if (-not $v -or ($cloudflare -and -not $id)) {
        [void][Windows.Forms.MessageBox]::Show('Preencha todos os campos habilitados.', 'Faltou um campo')
        return
    }
    try {
        if ($cloudflare) {
            Set-EnvVar $EnvPath 'CLOUDFLARE_API_TOKEN' $v
            Set-EnvVar $EnvPath 'CLOUDFLARE_ACCOUNT_ID' $id
        } else {
            Set-EnvVar $EnvPath 'JEV_API_KEY' $v
        }
    } catch {
        [void][Windows.Forms.MessageBox]::Show('Nao consegui gravar o .env. Feche o arquivo e tente de novo.', 'Erro')
        return
    }
    $chave.Clear(); $conta.Clear()
    [void][Windows.Forms.MessageBox]::Show('Gravado no .env.', 'Pronto')
    $janela.Close()
})

[void]$janela.ShowDialog()
$janela.Dispose()
Write-Output 'Janela fechada.'
