// Offline test helper for extended.py. All test data are fictional.
"use strict";
const fs = require("node:fs");
const vm = require("node:vm");
const readline = require("node:readline");
const realm = {window: Object.create(null), console: undefined};
vm.runInNewContext(fs.readFileSync(process.argv[2], "utf8"), realm);
const {sameEyeUncertainty, sameEyePersistence, sameEyeMissing} = realm.window;
const exportsBefore = Object.keys(realm.window).sort().join(",");
if (exportsBefore !== "sameEyeAudit,sameEyeMissing,sameEyePersistence,sameEyeUncertainty")
  throw new Error("Unexpected calculator exports.");

function invoke(fn, args) {
  try {
    return {ok: true, result: fn(...args)};
  } catch (error) {
    if (error.name !== "Error" || typeof error.message !== "string" || !error.message)
      throw new Error("Validation must throw a plain Error.");
    return {ok: false, message: error.message};
  }
}

const input = readline.createInterface({input: process.stdin, crlfDelay: Infinity});
let first = true;
input.on("line", line => {
  const args = JSON.parse(line);
  if (first) {
    // The first fixture is valid. Also challenge types that cannot travel as JSON.
    for (const [fn, size] of [[sameEyeUncertainty, 7], [sameEyePersistence, 5], [sameEyeMissing, 5]]) {
      for (let i = 2; i < size; i++) {
        for (const token of [undefined, NaN, Infinity, -Infinity, 1n]) {
          const invalid = args.slice(0, size);
          invalid[i] = token;
          if (invoke(fn, invalid).ok) throw new Error("Unexpected threshold accepted.");
        }
      }
    }
    first = false;
  }
  const response = [invoke(sameEyeUncertainty, args), invoke(sameEyePersistence, args.slice(0, 5)),
                    invoke(sameEyeMissing, args.slice(0, 5))];
  if (Object.keys(realm.window).sort().join(",") !== exportsBefore)
    throw new Error("Calculator wrote an unexpected global property.");
  process.stdout.write(JSON.stringify(response) + "\n");
});
