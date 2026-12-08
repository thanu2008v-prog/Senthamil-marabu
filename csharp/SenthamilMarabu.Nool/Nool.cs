// நூல் DSL — பிண்டம் › படலம் › ஓத்து › நூற்பா (பொருள். 470–474).
// senthamil_marabu/nool.py-இன் இணை; இலக்கணம் அங்கே. நூற்பாப் பாடம் மாறாது (பொருள். 652).
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace SenthamilMarabu.Nool;

/// <summary>சூத்திரம் (பொருள். 471).</summary>
public sealed record Noorpa(string Id, string Suttu, List<string> Vari, List<(string Peyar, string Saanru)> Utthi)
{
    public string Moolam => string.Join("\n", Vari);
    public int En => int.Parse(Id.Split('.')[1]);
}

/// <summary>ஓத்து (பொருள். 472).</summary>
public sealed class Othu
{
    public int En { get; init; }
    public string Name { get; init; } = "";
    public string Veechu { get; init; } = "";
    public string Path { get; set; } = "";
    public string Sha256 { get; set; } = "";
    public Dictionary<string, string> Thalaippu { get; } = new();   // உத்தி → மதிப்பு (பொருள். 656)
    public List<Noorpa> Noorpakkal { get; } = new();
}

/// <summary>படலம் (பொருள். 473).</summary>
public sealed class Padalam
{
    public int En { get; init; }
    public string Saavi { get; init; } = "";
    public string Name { get; init; } = "";
    public int Ennikkai { get; init; }
    public List<Othu> Othukkal { get; } = new();
}

/// <summary>பிண்டம் (பொருள். 474).</summary>
public sealed class Pindam
{
    public int En { get; init; }
    public string Name { get; init; } = "";
    public List<Padalam> Padalangal { get; } = new();
    public List<string> UtthiNoorpa { get; } = new();   // பொருள். 656 வரிகள்

    public IEnumerable<Noorpa> Noorpakkal =>
        Padalangal.SelectMany(p => p.Othukkal).SelectMany(o => o.Noorpakkal);

    public Noorpa Get(string id) =>
        Noorpakkal.FirstOrDefault(n => n.Id == id) ?? throw new KeyNotFoundException(id);
}

public sealed class DslException(string message) : Exception(message);

public static class NoolDsl
{
    public const string PindamFile = "செந்தமிழ்_மரபு.pindam";
    static readonly Regex NoorpaUtthi = new("^(.+?) «(.*)»$", RegexOptions.Compiled);

    static IEnumerable<(int Ln, string Line)> Lines(string text) =>
        text.Split('\n').Select((l, i) => (i + 1, l.TrimEnd('\r')))
            .Where(t => t.Item2.Length > 0 && !t.Item2.StartsWith('#'));

    public static (int PadalamEn, string Saavi, Othu Othu) ParseOthu(string text, string path = "")
    {
        Othu? othu = null; (int, string)? padalam = null; Noorpa? cur = null; bool ended = false;
        foreach (var (ln, line) in Lines(text))
        {
            if (ended) throw new DslException($"{path}:{ln}: «முடிவு»க்குப் பின் வரி");
            if (line.StartsWith("| "))
            {
                (cur ?? throw new DslException($"{path}:{ln}: நூற்பா இன்றி வரி")).Vari.Add(line[2..]);
                continue;
            }
            var sp = line.IndexOf(' ');
            var kw = sp < 0 ? line : line[..sp];
            var rest = sp < 0 ? "" : line[(sp + 1)..];
            switch (kw)
            {
                case "பிண்டம்": break;
                case "படலம்":
                    { var a = rest.Split(' ', 3); padalam = (int.Parse(a[0]), a[1]); break; }
                case "ஓத்து":
                    { var a = rest.Split(' ', 3); othu = new Othu { En = int.Parse(a[0]), Name = a[1].Replace('_', ' '), Veechu = a[2], Path = path }; break; }
                case "உத்தி":
                    {
                        var m = NoorpaUtthi.Match(rest);
                        if (m.Success)
                        {
                            if (cur is null) throw new DslException($"{path}:{ln}: நூற்பா இன்றி உத்திக் குறி");
                            if (!cur.Moolam.Contains(m.Groups[2].Value))
                                throw new DslException($"{path}:{ln}: உத்திச் சான்று «{m.Groups[2].Value}» நூற்பாவுள் இல்லை");
                            cur.Utthi.Add((m.Groups[1].Value, m.Groups[2].Value));
                        }
                        else
                        {
                            var i = rest.IndexOf(" = ", StringComparison.Ordinal);
                            if (i < 0) throw new DslException($"{path}:{ln}: உத்தி வரி வடிவம் தவறு");
                            if (cur is not null) throw new DslException($"{path}:{ln}: தலைப்பு உத்தி நூற்பாவுக்குப் பின்");
                            othu!.Thalaippu[rest[..i]] = rest[(i + 3)..];
                        }
                        break;
                    }
                case "நூற்பா":
                    { var a = rest.Split(' ', 2); cur = new Noorpa(a[0], a[1], new(), new()); othu!.Noorpakkal.Add(cur); break; }
                case "முடிவு": ended = true; break;
                default: throw new DslException($"{path}:{ln}: அறியாச் சொல் «{kw}»");
            }
        }
        if (othu is null || padalam is null || !ended) throw new DslException($"{path}: படலம் / ஓத்து / முடிவு இல்லை");
        return (padalam.Value.Item1, padalam.Value.Item2, othu);
    }

    public static Pindam Load(string root)
    {
        Pindam? pindam = null; Padalam? padalam = null;
        foreach (var (ln, line) in Lines(File.ReadAllText(System.IO.Path.Combine(root, PindamFile), Encoding.UTF8)))
        {
            if (line.StartsWith("| ")) { pindam!.UtthiNoorpa.Add(line[2..]); continue; }
            var sp = line.IndexOf(' ');
            var kw = sp < 0 ? line : line[..sp];
            var a = sp < 0 ? Array.Empty<string>() : line[(sp + 1)..].Split(' ');
            switch (kw)
            {
                case "பிண்டம்": pindam = new Pindam { En = int.Parse(a[0]), Name = a[1] }; break;
                case "படலம்":
                    padalam = new Padalam { En = int.Parse(a[0]), Saavi = a[1], Name = a[2], Ennikkai = int.Parse(a[3]) };
                    pindam!.Padalangal.Add(padalam); break;
                case "ஓத்து":
                    {
                        var bytes = File.ReadAllBytes(System.IO.Path.Combine(root, a[1]));
                        var h = Convert.ToHexString(SHA256.HashData(bytes)).ToLowerInvariant();
                        if (a[3] != "sha256:" + h) throw new DslException($"{a[1]}: கைரேகை ஒவ்வவில்லை");
                        var (pen, saavi, othu) = ParseOthu(Encoding.UTF8.GetString(bytes), a[1]);
                        if (pen != padalam!.En || saavi != padalam.Saavi || othu.En != int.Parse(a[0]))
                            throw new DslException($"{a[1]}: பிண்டக் கோப்புக்கும் ஓத்துக் கோப்புக்கும் இடம் ஒவ்வவில்லை");
                        if (othu.Noorpakkal.Count != int.Parse(a[2]))
                            throw new DslException($"{a[1]}: நூற்பா எண்ணிக்கை {othu.Noorpakkal.Count} ≠ {a[2]}");
                        othu.Sha256 = h;
                        padalam.Othukkal.Add(othu);
                        break;
                    }
                case "உத்தி": case "முடிவு": break;
                default: throw new DslException($"{PindamFile}:{ln}: அறியாச் சொல் «{kw}»");
            }
        }
        return pindam ?? throw new DslException("பிண்டம் இல்லை");
    }

    /// <summary>நூலின் தொகை (1602 · 3 · 27), முறை பிறழாமை, பொருள். 656.</summary>
    public static void Check(Pindam p)
    {
        int n = p.Noorpakkal.Count(), o = p.Padalangal.Sum(x => x.Othukkal.Count);
        if (n != 1602 || p.Padalangal.Count != 3 || o != 27)
            throw new DslException($"தொகை ஒவ்வவில்லை: {n} நூற்பா, {p.Padalangal.Count} படலம், {o} ஓத்து");
        foreach (var x in p.Padalangal)
        {
            var nums = x.Othukkal.SelectMany(t => t.Noorpakkal).Select(t => t.En).ToList();
            if (nums.Count != x.Ennikkai || !nums.SequenceEqual(Enumerable.Range(1, nums.Count)))
                throw new DslException($"{x.Saavi}: முறை பிறழ்ந்தது");
        }
        if (!p.UtthiNoorpa.SequenceEqual(p.Get("porul.656").Vari))
            throw new DslException("பொருள். 656 உத்திப் பட்டியல் ஒவ்வவில்லை");
    }
}
