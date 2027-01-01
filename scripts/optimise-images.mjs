// Turns originals in assets-inbox/photos into web sizes in public/photos.
// Re-encoding drops camera metadata, including GPS location.
import { mkdir, readdir } from "node:fs/promises";
import { join, parse } from "node:path";
import sharp from "sharp";

const source = "assets-inbox/photos";
const target = "public/photos";
await mkdir(target, { recursive: true });

let done = 0;
for (const file of await readdir(source)) {
  if (file.startsWith(".")) continue;
  if (!/\.(jpe?g|png|webp)$/i.test(file)) {
    console.warn(`Skipped ${file}: save it as JPG or PNG first`);
    continue;
  }
  for (const width of [640, 1280]) {
    await sharp(join(source, file))
      .rotate()
      .resize({ width, height: width, fit: "inside", withoutEnlargement: true })
      .webp({ quality: 80 })
      .toFile(join(target, `${parse(file).name}-${width}.webp`));
  }
  done++;
}
console.log(`Optimised ${done} photo(s)`);
