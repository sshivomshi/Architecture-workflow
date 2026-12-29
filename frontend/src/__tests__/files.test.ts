import { describe, expect, it } from "vitest";
import { formatBytes, MAX_UPLOAD_BYTES, validateClientFile } from "@/lib/files";

describe("file helpers", () => {
  it("formats byte sizes cleanly", () => {
    expect(formatBytes(512)).toBe("512 B");
    expect(formatBytes(2048)).toBe("2.0 KB");
    expect(formatBytes(5 * 1024 * 1024)).toBe("5.00 MB");
  });

  it("accepts valid PDF, PNG, and JPG filenames", () => {
    expect(validateClientFile({ name: "plan.pdf", size: 1024 })).toBeNull();
    expect(validateClientFile({ name: "floor.PNG", size: 2048 })).toBeNull();
    expect(validateClientFile({ name: "elevation.jpg", size: 4096 })).toBeNull();
    expect(validateClientFile({ name: "detail.jpeg", size: 4096 })).toBeNull();
  });

  it("rejects unsupported formats, empty files, and oversized files", () => {
    expect(validateClientFile({ name: "malware.exe", size: 100 })).toMatch(/Unsupported format/);
    expect(validateClientFile({ name: "empty.pdf", size: 0 })).toMatch(/empty/);
    expect(validateClientFile({ name: "huge.pdf", size: MAX_UPLOAD_BYTES + 1 })).toMatch(/limit/);
  });
});
