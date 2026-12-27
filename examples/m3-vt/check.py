# SPDX-License-Identifier: Apache-2.0
"""Deterministic offline checks for zxing/zxing at 9ffe6068c4d625d43d137f3dbac864336a472a02."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from subprocess import run
import sys

HERE = Path(__file__).resolve().parent
PINNED = {
    "core/src/main/java/com/google/zxing/BarcodeFormat.java": "60ce1aeaa312e4a796fb9a099218999f0ddd0f0e39a188fced3af8650db71f41",
    "core/src/main/java/com/google/zxing/BinaryBitmap.java": "7ff66cdbc6c7078949da7f1e0f388d69fc6ec7efb35854f0eb69bb60b188ddb0",
    "core/src/main/java/com/google/zxing/NotFoundException.java": "6e0367a10bed243d2d92c44092c00f693ea1f8f4252645fc59fe508540adcfb7",
    "core/src/main/java/com/google/zxing/DecodeHintType.java": "7b83b2b6ce3d3c4cacb892ae7a3cf4e607b90d30fd52eeee08bc814a40dea455",
    "core/src/main/java/com/google/zxing/MultiFormatReader.java": "cf19e958e9942615a4c78142bcb5805aa130fa69fe8551bbfb61b485f1e379f9",
    "core/src/main/java/com/google/zxing/Result.java": "b94e7b9477ea13719d8e968ed03946d6f4d7ced49393668605bb242b07d4f1d7"
}

if len(sys.argv) > 2:
    raise SystemExit("Expected at most one local source root")
root = Path(sys.argv[1]) if len(sys.argv) == 2 else None
if root:
    for path, digest in PINNED.items():
        if sha256((root / path).read_bytes()).hexdigest() != digest:
            raise SystemExit("SDK file changed, review required for " + path)
    print("Pinned source match", len(PINNED))

with TemporaryDirectory() as tmp:
    work = Path(tmp)
    doubles = {
        "BarcodeFormat.java": """package com.google.zxing;
public enum BarcodeFormat { QR_CODE, OTHER }""",
        "DecodeHintType.java": """package com.google.zxing;
public enum DecodeHintType { POSSIBLE_FORMATS }""",
        "NotFoundException.java": """package com.google.zxing;
public class NotFoundException extends Exception {}""",
        "Result.java": """package com.google.zxing;
public record Result(String getText, BarcodeFormat getBarcodeFormat) {}""",
        "BinaryBitmap.java": """package com.google.zxing;
public record BinaryBitmap(int getWidth, int getHeight, Result result) {}""",
        "MultiFormatReader.java": """package com.google.zxing;
public final class MultiFormatReader {
    public static int resets;
    public void reset() { ++resets; }
    public Result decode(BinaryBitmap crop, java.util.Map<DecodeHintType,?> hints)
            throws NotFoundException {
        assert hints.get(DecodeHintType.POSSIBLE_FORMATS).equals(java.util.List.of(BarcodeFormat.QR_CODE));
        if (crop.result() == null) throw new NotFoundException();
        return crop.result();
    }
}""",
        "Check.java": """
import com.google.zxing.*;
import java.util.Map;
class Check {
    public static void main(String[] args) {
        var map = Map.of("DOOR1","ENTRY", "BAD","file:/invalid", "file:/invalid","ENTRY");
        var result = new Result("DOOR1", BarcodeFormat.QR_CODE);
        var crop = new BinaryBitmap(32, 32, result);
        assert ApprovedQr.resolve(false, crop, map).isEmpty();
        assert ApprovedQr.resolve(true, new BinaryBitmap(3000,3000,result), map).isEmpty();
        assert MultiFormatReader.resets == 0;
        assert ApprovedQr.resolve(true, crop, map).orElseThrow().equals("ENTRY");
        for (var value : new Result[]{null, new Result("DOOR1", BarcodeFormat.OTHER),
                new Result("BAD", BarcodeFormat.QR_CODE), new Result("file:/invalid", BarcodeFormat.QR_CODE),
                new Result("UNLISTED", BarcodeFormat.QR_CODE)}) {
            assert ApprovedQr.resolve(true, new BinaryBitmap(32, 32, value), map).isEmpty();
        }
        assert MultiFormatReader.resets == 6;
    }
}"""
    }
    for name, source in doubles.items():
        (work / name).write_text(source, encoding="utf-8")
    run(["java", "-XX:-UsePerfData", "-m", "jdk.compiler/com.sun.tools.javac.Main",
         "-d", work, *HERE.glob("*.java"), *work.glob("*.java")], check=True)
    run(["java", "-XX:-UsePerfData", "-ea", "-cp", work, "Check"], check=True)
    print("Host checks passed")
