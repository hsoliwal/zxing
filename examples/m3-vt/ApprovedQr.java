// SPDX-License-Identifier: Apache-2.0
import com.google.zxing.BarcodeFormat;
import com.google.zxing.BinaryBitmap;
import com.google.zxing.DecodeHintType;
import com.google.zxing.MultiFormatReader;
import com.google.zxing.NotFoundException;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.regex.Pattern;

/** Resolve one locally supplied sign crop to a separately approved catalogue key. */
public final class ApprovedQr {
    private static final Pattern KEY = Pattern.compile("[A-Z0-9_-]{1,48}");

    private ApprovedQr() { }

    /** No URI handling, text logging, image storage or permission decision. */
    public static Optional<String> resolve(boolean authorized, BinaryBitmap crop, Map<String, String> registry) {
        if (!authorized || crop == null || registry == null || crop.getWidth() <= 0 || crop.getHeight() <= 0
                || (long) crop.getWidth() * crop.getHeight() > 4_000_000) {
            return Optional.empty();
        }
        var reader = new MultiFormatReader();
        try {
            var result = reader.decode(crop, Map.of(DecodeHintType.POSSIBLE_FORMATS, List.of(BarcodeFormat.QR_CODE)));
            String alias = result.getText();
            if (result.getBarcodeFormat() != BarcodeFormat.QR_CODE || alias == null || !KEY.matcher(alias).matches()) {
                return Optional.empty();
            }
            String key = registry.get(alias);
            return key != null && KEY.matcher(key).matches() ? Optional.of(key) : Optional.empty();
        } catch (NotFoundException missing) {
            return Optional.empty();
        } finally {
            reader.reset();
        }
    }
}
