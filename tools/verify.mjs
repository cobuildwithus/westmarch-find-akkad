import { createHash } from "node:crypto"

const hash = (bytes) => createHash("sha256").update(bytes).digest("hex")
const norm = (s) => String(s ?? "").trim().toLowerCase()

function targetMatchesPayload(target, rawText) {
  const cdli = /^uri:cdli:(P\d{6})$/i.exec(target)
  const doi = /^uri:doi:(.+)$/i.exec(target)
  const site = /^uri:site:([a-z0-9][a-z0-9_-]{1,63})$/i.exec(target)
  let parsed = null
  try {
    parsed = JSON.parse(rawText)
  } catch {
    parsed = null
  }
  if (cdli) {
    const pid = norm(cdli[1])
    const num = String(Number(pid.slice(1)))
    if (parsed && typeof parsed === "object") {
      const ids = [parsed.universalId, parsed.displayId, parsed.designation, parsed.id != null ? "p" + String(parsed.id).padStart(6, "0") : "", String(parsed.id ?? "")].map(norm)
      return ids.includes(pid) || ids.includes(num)
    }
    return norm(rawText).includes(pid)
  }
  if (doi) {
    const d = norm(doi[1])
    const t = "doi-" + d.replaceAll("/", "~")
    if (parsed && typeof parsed === "object") {
      const ids = [parsed.universalId, parsed.displayId, parsed.doi, parsed.external_ref].map(norm)
      return ids.some((id) => id === d || id === t)
    }
    return norm(rawText).includes(d)
  }
  if (site) {
    const slug = norm(site[1])
    return norm(rawText).includes(slug) || (parsed && typeof parsed === "object" && norm(parsed.siteSlug) === slug)
  }
  return false
}

const chunks = []
for await (const chunk of process.stdin) chunks.push(chunk)
const { entry, inputs, controls } = JSON.parse(Buffer.concat(chunks).toString("utf8"))
const [target] = entry.targets ?? []

const controlsOk =
  Array.isArray(controls) &&
  controls.length > 0 &&
  controls.every((c) => targetMatchesPayload(c.target, JSON.stringify(c.response)) === c.expected)

let passed = false
let digestSummary = null
if (controlsOk && entry.kind === "result" && entry.targets?.length === 1 && inputs.length >= 1) {
  const matched = []
  let valid = true
  for (const { lock, bytesBase64 } of inputs) {
    const bytes = Buffer.from(bytesBase64, "base64")
    if (hash(bytes) !== lock.sha256) {
      valid = false
      break
    }
    if (targetMatchesPayload(target, bytes.toString("utf8"))) {
      matched.push({ canonicalId: lock.canonicalId, sha256: lock.sha256, bytes: bytes.length })
    }
  }
  if (valid && matched.length >= 1) {
    passed = true
    digestSummary = { target, matched }
  }
}

const artifactBytes = passed && digestSummary ? Buffer.from(JSON.stringify(digestSummary)) : null
console.log(
  JSON.stringify({
    outcome: passed ? "pass" : "fail",
    verifyMode: "certificate",
    measuredChecked: passed ? 1 : 0,
    ...(artifactBytes && {
      artifactSha256: hash(artifactBytes),
      artifactBase64: artifactBytes.toString("base64"),
    }),
    target: passed ? target : undefined,
    runtime: { node: process.version },
    summary: passed
      ? `Verified ${target} against ${digestSummary.matched.length} pinned archaeological source blob(s).`
      : `Pinned source bytes failed identity check for ${target ?? "unknown target"}.`,
  })
)
