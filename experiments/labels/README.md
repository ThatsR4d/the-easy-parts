# Check what gets printed

The December 15, 2026 [brief](brief.txt) specifies a partial US Letter sheet. Three submissions under `records` use the same inline [Nayuki encoder](https://www.nayuki.io/page/qr-code-generator-library). Read each answer beside its record and print results. [Use the smallest passing app](https://thatsr4d.github.io/the-easy-parts/labs/equipment.html) with fictional IDs.

All three passed the development cases and the separate 1,000-ID holdout. After 29 skipped cells, 35 pages were needed. The control swaps just two printed text nodes. All nine codes still decode but only seven match their visible IDs. The [browser exercise](https://thatsr4d.github.io/the-easy-parts/labs/labels.html) uses jsQR to repeat the idea from pixels. The original verifier reads PDFs with Poppler and ZXing. Physical alignment still requires a printer.

To repeat on Linux, use a dedicated Python environment with Playwright 1.66.0, Pillow 13.0.0 and zxing-cpp 3.2.2, Google Chrome at `/opt/google/chrome/chrome`, Poppler utilities, bubblewrap, fonts and unprivileged user namespaces. Use the standard Linux /usr layout. The isolated process gets a read-only runtime and its own temporary storage.

```sh
cd experiments/labels
for lane in A F O
do
  python3 verify.py "records/$lane" --holdout
done
python3 labelui.py
```

The last probe supplies a duplicate on line 999. Confirm focus, selection and scrolling against [the observed result](selection.json). This was a follow-up observation about the selected app.
