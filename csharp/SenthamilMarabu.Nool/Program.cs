// dotnet run --project csharp/SenthamilMarabu.Nool -- [nool அடைவு] [நூற்பா id …]
using System.Text;
using SenthamilMarabu.Nool;

Console.OutputEncoding = Encoding.UTF8;
var root = args.Length > 0 ? args[0] : FindRoot();
var p = NoolDsl.Load(root);
NoolDsl.Check(p);

Console.WriteLine($"பிண்டம்: {p.Name} — {p.Noorpakkal.Count()} நூற்பா");
foreach (var x in p.Padalangal)
    Console.WriteLine($"  படலம் {x.En} {x.Name}: {x.Ennikkai} நூற்பா, {x.Othukkal.Count} ஓத்து");
Console.WriteLine("சோதனை சரி — தொகை, முறை பிறழாமை, கைரேகை, பொருள். 656");

foreach (var id in args.Skip(1))
{
    var n = p.Get(id);
    Console.WriteLine($"\n{n.Suttu}\n{n.Moolam}");
    foreach (var (peyar, saanru) in n.Utthi) Console.WriteLine($"  உத்தி: {peyar} «{saanru}»");
}

static string FindRoot()
{
    for (var d = new DirectoryInfo(AppContext.BaseDirectory); d is not null; d = d.Parent)
        if (File.Exists(Path.Combine(d.FullName, "nool", NoolDsl.PindamFile))) return Path.Combine(d.FullName, "nool");
    for (var d = new DirectoryInfo(Directory.GetCurrentDirectory()); d is not null; d = d.Parent)
        if (File.Exists(Path.Combine(d.FullName, "nool", NoolDsl.PindamFile))) return Path.Combine(d.FullName, "nool");
    throw new DirectoryNotFoundException("nool/ இல்லை");
}
