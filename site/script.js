const editor = document.querySelector("#code");
const samples = document.querySelector(".samples");
const copyButton = document.querySelector("#copy");

const texts = {
  javascript: editor.value,
  python: `def report(rows, limit=1048576):
    # TODO drop the #0b7f56 header
    names = [row["name"] for row in rows]
    print(names[0], "done (ok)")
    return {"total": len(names)}

started = 1766680000`,
  css: `.badge {
  color: #ffffff;
  background: #ff5733;
  border: 1px solid #2563eb;
  width: calc((100% - 24px) / 3); /* FIXME gap */
}

960/4=`,
  log: `1766680000 boot ok, 1048576 bytes free
1766680042 token=ghp_notARealKey1234567
1766681337 BUG retry failed (code 500)

1337-42=`,
};

function readSetting() {
  return getComputedStyle(document.querySelector("#setting"), "::before").content;
}

function plainText(content) {
  return [...content.matchAll(/"((?:\\.|[^"\\])*)"/g)]
    .map(([, part]) => part.replaceAll('\\"', '"'))
    .join("");
}

function showSample(event) {
  const chosen = event.target.dataset.sample;
  if (chosen) editor.value = texts[chosen];
}

async function copySetting() {
  const label = copyButton.querySelector("span");
  await navigator.clipboard.writeText(plainText(readSetting()));
  label.textContent = "Copied";
  setTimeout(() => (label.textContent = "Copy CSS"), 1500);
}

samples.hidden = false;
copyButton.hidden = false;
samples.addEventListener("click", showSample);
copyButton.addEventListener("click", copySetting);
