// Exporta lista de funções e decompilação C por função.
// Uso headless: -postScript ExportFuncs.java <dir_saida>
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import java.io.File;
import java.io.PrintWriter;
import java.nio.file.Files;

public class ExportFuncs extends GhidraScript {
    @Override public void run() throws Exception {
        String outDir = getScriptArgs().length > 0 ? getScriptArgs()[0] : "/tmp/funcs";
        new File(outDir).mkdirs();
        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);
        PrintWriter index = new PrintWriter(new File(outDir, "index.tsv"));
        index.println("addr\tsize\tname\tfile");
        FunctionIterator it = currentProgram.getFunctionManager().getFunctions(true);
        int n = 0;
        while (it.hasNext() && !monitor.isCancelled()) {
            Function f = it.next();
            long addr = f.getEntryPoint().getOffset();
            long size = f.getBody().getNumAddresses();
            String fname = String.format("%08x.c", addr);
            DecompileResults res = decomp.decompileFunction(f, 60, monitor);
            String code = (res != null && res.getDecompiledFunction() != null)
                ? res.getDecompiledFunction().getC() : "// decompile failed\n";
            Files.writeString(new File(outDir, fname).toPath(), code);
            index.printf("%08x\t%d\t%s\t%s%n", addr, size, f.getName(), fname);
            n++;
        }
        index.close();
        println("ExportFuncs: " + n + " funcoes -> " + outDir);
    }
}
