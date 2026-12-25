// Instalador da traducao PT-BR de Attack on Titan 2: Final Battle.
// Nao contem arquivos do jogo: aplica diferencas sobre a copia de cada pessoa e sabe desfazer.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Tradução PT-BR - Attack on Titan 2: Final Battle")]
[assembly: AssemblyVersion("1.1.0.0")]

class Erro : Exception { public Erro(string m) : base(m) { } }

class Entrada { public int Num; public byte[] Antes, Depois; public int Tam; public List<object[]> Ops; }
class Arquivo { public string Nome; public long Tam; public int Qtd; public List<Entrada> Itens = new List<Entrada>(); }

static class Motor {
    const uint Magia = 0x00077DF9; const int Alinha = 256, Pedaco = 32768; const string Pasta = "_backup_ptbr";
    public static List<Arquivo> Pacote() {
        using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream("traducao.dat")) {
            var m = new byte[8]; s.Read(m, 0, 8); if (Encoding.ASCII.GetString(m, 0, 6) != "AOTPT1") throw new Erro("Pacote da tradução danificado.");
            var t = new byte[4]; s.Read(t, 0, 4); var d = new byte[BitConverter.ToInt32(t, 0)];
            using (var z = new DeflateStream(s, CompressionMode.Decompress)) Ler(z, d, d.Length);
            var r = new BinaryReader(new MemoryStream(d)); var l = new List<Arquivo>();
            while (r.BaseStream.Position < d.Length) {
                var a = new Arquivo(); a.Nome = Encoding.ASCII.GetString(r.ReadBytes(r.ReadUInt16())); a.Tam = r.ReadInt64(); a.Qtd = r.ReadInt32(); int n = r.ReadInt32();
                for (int i = 0; i < n; i++) {
                    var e = new Entrada { Num = r.ReadInt32(), Antes = r.ReadBytes(32), Depois = r.ReadBytes(32), Tam = r.ReadInt32(), Ops = new List<object[]>() }; int o = r.ReadInt32();
                    for (int j = 0; j < o; j++) { if (r.ReadByte() == 0) e.Ops.Add(new object[] { r.ReadInt32(), r.ReadInt32() }); else e.Ops.Add(new object[] { r.ReadBytes(r.ReadInt32()) }); }
                    a.Itens.Add(e);
                }
                l.Add(a);
            }
            return l;
        }
    }
    static void Ler(Stream s, byte[] b, int n) { int p = 0; while (p < n) { int k = s.Read(b, p, n - p); if (k <= 0) throw new Erro("Fim inesperado de arquivo."); p += k; } }
    static byte[] Hash(byte[] b) { using (var h = SHA256.Create()) return h.ComputeHash(b); }
    static bool Igual(byte[] a, byte[] b) { return a != null && b != null && a.SequenceEqual(b); }
    static byte[] Indice(Stream f) {
        f.Position = 0; var c = new byte[16]; Ler(f, c, 16); if (BitConverter.ToUInt32(c, 0) != Magia) throw new Erro("Arquivo do jogo em formato desconhecido.");
        int n = BitConverter.ToInt32(c, 4); if (n <= 0 || n > 1000000) throw new Erro("Arquivo do jogo danificado."); var t = new byte[16 + 16 * n]; f.Position = 0; Ler(f, t, t.Length); return t;
    }
    static byte[] Entrada(Stream f, byte[] ix, int i) {
        int p = 16 + 16 * i; long off = BitConverter.ToInt64(ix, p) * Alinha; int c = BitConverter.ToInt32(ix, p + 8), u = BitConverter.ToInt32(ix, p + 12);
        if (off + c > f.Length) return null; f.Position = off; var d = new byte[c]; Ler(f, d, c); if (u == 0) return d;
        if (BitConverter.ToInt32(d, 0) != u) return null; var o = new byte[u]; int q = 4, w = 0;
        while (w < u) {
            int k = BitConverter.ToInt32(d, q); using (var z = new DeflateStream(new MemoryStream(d, q + 6, k - 6), CompressionMode.Decompress)) { int n = Math.Min(Pedaco, u - w); var b = new byte[n]; Ler(z, b, n); Buffer.BlockCopy(b, 0, o, w, n); w += n; }
            q += 4 + k;
        }
        return o;
    }
    static byte[] Compacta(byte[] d) {
        var s = new MemoryStream(); var w = new BinaryWriter(s); w.Write(d.Length);
        for (int p = 0; p < d.Length; p += Pedaco) {
            int n = Math.Min(Pedaco, d.Length - p); var m = new MemoryStream(); m.WriteByte(0x78); m.WriteByte(0xDA);
            using (var z = new DeflateStream(m, CompressionLevel.Optimal, true)) z.Write(d, p, n);
            uint a = 1, b = 0; for (int i = 0; i < n; i++) { a = (a + d[p + i]) % 65521; b = (b + a) % 65521; }
            uint ad = b << 16 | a; m.WriteByte((byte)(ad >> 24)); m.WriteByte((byte)(ad >> 16)); m.WriteByte((byte)(ad >> 8)); m.WriteByte((byte)ad);
            w.Write((int)m.Length); w.Write(m.ToArray());
        }
        w.Write(0); return s.ToArray();
    }
    static byte[] Aplica(byte[] o, Entrada e) {
        var r = new byte[e.Tam]; int p = 0;
        foreach (var x in e.Ops) { if (x.Length == 2) { Buffer.BlockCopy(o, (int)x[0], r, p, (int)x[1]); p += (int)x[1]; } else { var b = (byte[])x[0]; Buffer.BlockCopy(b, 0, r, p, b.Length); p += b.Length; } }
        if (p != e.Tam || !Igual(Hash(r), e.Depois)) throw new Erro("Resultado inesperado ao montar a tradução; nada foi alterado."); return r;
    }
    public static string Regiao(string jogo) {
        foreach (var p in new[] { Path.Combine(jogo, "LINKDATA", "REGION"), jogo }) if (File.Exists(Path.Combine(p, "LINKDATA_REGION_EU.BIN"))) return p;
        return null;
    }
    static void Livre() { if (Process.GetProcessesByName("AOT2_EU").Length > 0) throw new Erro("O jogo está aberto. Feche o jogo e tente de novo."); }
    static bool Original(string caminho, Arquivo a, Action<double> av) {
        using (var f = new FileStream(caminho, FileMode.Open, FileAccess.Read, FileShare.Read)) {
            var ix = Indice(f); if (BitConverter.ToInt32(ix, 4) != a.Qtd) return false; int i = 0;
            foreach (var e in a.Itens) { var d = Entrada(f, ix, e.Num); if (d == null || !Igual(Hash(d), e.Antes)) return false; av(++i / (double)a.Itens.Count); }
        }
        return true;
    }
    // Copia de seguranca: tamanho original + indice original + hash do indice traduzido. Os dados originais nunca sao tocados.
    static string Copia(string reg, string nome) { return Path.Combine(reg, Pasta, Path.GetFileName(nome) + ".indice"); }
    static void Desfaz(string reg, Arquivo a, Action<double> av) {
        string alvo = Path.Combine(reg, a.Nome), cp = Copia(reg, a.Nome), cheia = Path.Combine(reg, Pasta, Path.GetFileName(a.Nome));
        if (File.Exists(cp)) {
            var b = File.ReadAllBytes(cp); if (b.Length < 48 || Encoding.ASCII.GetString(b, 0, 8) != "AOTPTIX1") throw new Erro("Cópia de segurança danificada. Use \"Verificar integridade\" na Steam.");
            long tam = BitConverter.ToInt64(b, 8); var novo = b.Skip(16).Take(32).ToArray(); var velho = b.Skip(48).ToArray();
            using (var f = new FileStream(alvo, FileMode.Open, FileAccess.ReadWrite, FileShare.Read)) {
                var at = Indice(f); bool nosso = Igual(Hash(at), novo), orig = Igual(at, velho);
                if ((nosso || orig) && f.Length >= tam) { f.Position = 0; f.Write(velho, 0, velho.Length); f.Flush(true); f.SetLength(tam); f.Flush(true); }
                // senao: a Steam trocou o arquivo; a copia nao serve mais e o arquivo atual fica como esta
            }
            File.Delete(cp);
        } else if (File.Exists(cheia) && !Original(alvo, a, x => { })) {
            if (!Original(cheia, a, x => { })) throw new Erro("A cópia de segurança antiga não confere. Use \"Verificar integridade\" na Steam.");
            string tmp = alvo + ".novo"; File.Copy(cheia, tmp, true); File.Replace(tmp, alvo, null);
        }
        av(1);
    }
    static void Arruma(string reg) { var p = Path.Combine(reg, Pasta); if (Directory.Exists(p) && !Directory.EnumerateFileSystemEntries(p).Any()) Directory.Delete(p); }
    public static void Restaurar(string jogo, Action<string, double> av) {
        Livre(); var reg = Regiao(jogo); if (reg == null) throw new Erro("Não encontrei o jogo nesta pasta."); var pk = Pacote(); int i = 0;
        foreach (var a in pk) if (File.Exists(Path.Combine(reg, a.Nome))) { int k = i++; Desfaz(reg, a, x => av("Restaurando o original...", (k + x) / pk.Count)); }
        Arruma(reg);
        foreach (var a in pk) { var p = Path.Combine(reg, a.Nome); if (File.Exists(p) && !Original(p, a, x => { })) throw new Erro("Os arquivos não voltaram ao original. Na Steam: Propriedades > Arquivos instalados > Verificar integridade."); }
    }
    public static void Instalar(string jogo, Action<string, double> av) {
        Livre(); var reg = Regiao(jogo); if (reg == null) throw new Erro("Não encontrei o jogo nesta pasta."); av("Abrindo o pacote...", 0); var pk = Pacote();
        if (!File.Exists(Path.Combine(reg, pk[1].Nome))) throw new Erro("Esta tradução é para Attack on Titan 2: Final Battle. A expansão não foi encontrada nesta pasta.");
        foreach (var a in pk) if (!File.Exists(Path.Combine(reg, a.Nome))) throw new Erro("Falta um arquivo do jogo: " + Path.GetFileName(a.Nome) + ". Na Steam: Propriedades > Arquivos instalados > Verificar integridade.");
        if (new DriveInfo(Path.GetPathRoot(Path.GetFullPath(reg))).AvailableFreeSpace < 400L << 20) throw new Erro("Libere pelo menos 400 MB no disco do jogo.");
        foreach (var a in pk) Desfaz(reg, a, x => { });
        int i = 0;
        foreach (var a in pk) { int k = i++; if (!Original(Path.Combine(reg, a.Nome), a, x => av("Conferindo os arquivos do jogo...", .3 * (k + x) / pk.Count))) throw new Erro("Os arquivos do jogo são de outra versão ou já foram modificados.\n\nNa Steam: Propriedades > Arquivos instalados > Verificar integridade. Depois, tente de novo."); }
        Directory.CreateDirectory(Path.Combine(reg, Pasta)); i = 0;
        try {
            foreach (var a in pk) { int k = i++; Grava(reg, a, x => av("Instalando a tradução...", .3 + .7 * (k + x) / pk.Count)); }
        } catch { foreach (var a in pk) try { Desfaz(reg, a, x => { }); } catch { } Arruma(reg); throw; }
        av("Tradução instalada.", 1);
    }
    static void Grava(string reg, Arquivo a, Action<double> av) {
        using (var f = new FileStream(Path.Combine(reg, a.Nome), FileMode.Open, FileAccess.ReadWrite, FileShare.Read)) {
            var velho = Indice(f); var novo = (byte[])velho.Clone(); long tam = f.Length; int i = 0;
            // 1. os dados novos vao para o fim do arquivo, ainda sem uso; 2. copia do indice; 3. o indice passa a apontar para eles
            string cp = Copia(reg, a.Nome); var blocos = new List<KeyValuePair<long, byte[]>>(); long fim = tam;
            foreach (var e in a.Itens) {
                var d = Aplica(Entrada(f, velho, e.Num), e); var c = Compacta(d); fim = (fim + Alinha - 1) / Alinha * Alinha; blocos.Add(new KeyValuePair<long, byte[]>(fim, c)); int p = 16 + 16 * e.Num;
                Buffer.BlockCopy(BitConverter.GetBytes(fim / Alinha), 0, novo, p, 8); Buffer.BlockCopy(BitConverter.GetBytes(c.Length), 0, novo, p + 8, 4); Buffer.BlockCopy(BitConverter.GetBytes(d.Length), 0, novo, p + 12, 4);
                fim += c.Length; av(.8 * ++i / a.Itens.Count);
            }
            using (var s = new FileStream(cp + ".tmp", FileMode.Create)) { var w = new BinaryWriter(s); w.Write(Encoding.ASCII.GetBytes("AOTPTIX1")); w.Write(tam); w.Write(Hash(novo)); w.Write(velho); w.Flush(); s.Flush(true); }
            File.Delete(cp); File.Move(cp + ".tmp", cp);
            f.SetLength((fim + Alinha - 1) / Alinha * Alinha); foreach (var b in blocos) { f.Position = b.Key; f.Write(b.Value, 0, b.Value.Length); } f.Flush(true);
            foreach (var e in a.Itens) if (!Igual(Hash(Entrada(f, novo, e.Num)), e.Depois)) throw new Erro("Falha na gravação; o original foi restaurado.");
            f.Position = 0; f.Write(novo, 0, novo.Length); f.Flush(true); av(1);
        }
    }
    public static string Situacao(string jogo) {
        var r = jogo == null ? null : Regiao(jogo); if (r == null) return "Escolha a pasta do jogo (a que contém AOT2_EU.exe).";
        return File.Exists(Copia(r, "LINKDATA_REGION_EDEN_EU.BIN")) ? "A tradução está instalada." : "Jogo encontrado. Pronto para instalar.";
    }
    public static string Procura() {
        var bases = new List<string>();
        foreach (var k in new[] { @"HKEY_CURRENT_USER\Software\Valve\Steam|SteamPath", @"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam|InstallPath" }) { var q = k.Split('|'); var v = Registry.GetValue(q[0], q[1], null) as string; if (v != null) bases.Add(v.Replace('/', '\\')); }
        foreach (var b in bases.ToArray()) { var v = Path.Combine(b, "steamapps", "libraryfolders.vdf"); if (File.Exists(v)) foreach (Match m in Regex.Matches(File.ReadAllText(v), "\"path\"\\s+\"([^\"]+)\"")) bases.Add(m.Groups[1].Value.Replace("\\\\", "\\")); }
        return bases.Select(b => Path.Combine(b, "steamapps", "common", "AoT2")).FirstOrDefault(p => Regiao(p) != null);
    }
}

class Janela : Form {
    TextBox pasta = new TextBox { Left = 20, Top = 96, Width = 420 }; Button esc = new Button { Left = 448, Top = 94, Width = 92, Height = 27, Text = "Procurar..." };
    Label sit = new Label { Left = 20, Top = 128, Width = 520, Height = 22 }; ProgressBar bar = new ProgressBar { Left = 20, Top = 156, Width = 520, Height = 18, Maximum = 1000 };
    Button ins = new Button { Left = 20, Top = 192, Width = 250, Height = 40, Text = "Instalar tradução" }, res = new Button { Left = 290, Top = 192, Width = 250, Height = 40, Text = "Voltar ao original" };
    public Janela() {
        Text = "Attack on Titan 2: Final Battle - Tradução PT-BR"; ClientSize = new Size(560, 286); FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen; Font = new Font("Segoe UI", 9.5f);
        Controls.Add(new Label { Left = 18, Top = 14, Width = 530, Height = 30, Text = "Tradução para o português do Brasil", Font = new Font("Segoe UI", 14f, FontStyle.Bold) });
        Controls.Add(new Label { Left = 20, Top = 48, Width = 530, Height = 44, Text = "Troca o inglês pelo português; as vozes não mudam. Deixe o jogo em inglês.\nPasta do jogo:" });
        Controls.Add(new Label { Left = 20, Top = 246, Width = 530, Height = 34, ForeColor = Color.DimGray, Font = new Font("Segoe UI", 8.5f), Text = "Projeto de fã, gratuito e não oficial. É preciso ter o jogo original.\nAttack on Titan 2 é de KOEI TECMO GAMES; Attack on Titan é de Hajime Isayama / Kodansha." });
        Controls.AddRange(new Control[] { pasta, esc, sit, bar, ins, res }); pasta.TextChanged += (a, b) => Ve(); pasta.Text = Motor.Procura() ?? ""; Ve();
        esc.Click += (a, b) => { using (var d = new FolderBrowserDialog { Description = "Escolha a pasta do jogo (AoT2)", SelectedPath = pasta.Text }) if (d.ShowDialog(this) == DialogResult.OK) pasta.Text = d.SelectedPath; };
        ins.Click += (a, b) => Roda(Motor.Instalar, "Tradução instalada!\n\nAbra o jogo com o idioma da Steam em inglês."); res.Click += (a, b) => Roda(Motor.Restaurar, "O jogo voltou ao original.");
    }
    void Ve() { try { sit.Text = Motor.Situacao(pasta.Text.Trim()); ins.Enabled = res.Enabled = pasta.Text.Trim() != "" && Motor.Regiao(pasta.Text.Trim()) != null; } catch { ins.Enabled = res.Enabled = false; } }
    void Roda(Action<string, Action<string, double>> f, string ok) {
        ins.Enabled = res.Enabled = esc.Enabled = pasta.Enabled = ControlBox = false; var p = pasta.Text.Trim();
        new Thread(() => {
            string e = null; try { f(p, (t, x) => BeginInvoke((Action)(() => { sit.Text = t; bar.Value = Math.Max(0, Math.Min(1000, (int)(x * 1000))); }))); }
            catch (Erro x) { e = x.Message; } catch (UnauthorizedAccessException) { e = "Sem permissão para gravar na pasta do jogo. Clique com o botão direito no instalador e escolha \"Executar como administrador\"."; } catch (Exception x) { e = "Erro inesperado: " + x.Message; }
            BeginInvoke((Action)(() => { ControlBox = esc.Enabled = pasta.Enabled = true; bar.Value = 0; Ve(); MessageBox.Show(this, e ?? ok, Text, MessageBoxButtons.OK, e == null ? MessageBoxIcon.Information : MessageBoxIcon.Warning); }));
        }) { IsBackground = false }.Start();
    }
    [STAThread] static int Main(string[] a) {
        if (a.Length == 2 && (a[0] == "/instalar" || a[0] == "/restaurar")) { try { if (a[0] == "/instalar") Motor.Instalar(a[1], (t, x) => { }); else Motor.Restaurar(a[1], (t, x) => { }); return 0; } catch (Exception e) { File.WriteAllText(Path.Combine(Path.GetTempPath(), "aot2_ptbr_erro.txt"), e.ToString()); return 1; } }
        Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false); Application.Run(new Janela()); return 0;
    }
}
