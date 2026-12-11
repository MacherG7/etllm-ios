# etLLM für iPhone (inoffizieller Build)

Baut die ExecuTorch-App `etLLM` ([Unsloth-Anleitung](https://unsloth.ai/docs/basics/inference-and-deployment/deploy-llms-phone#ios-deployment)) als IPA.

## Source URL für StikStore / SideStore / AltStore

    https://github.com/MacherG7/etllm-ios/releases/latest/download/source.json

IPA der ExecuTorch-Demo-App aus [meta-pytorch/executorch-examples](https://github.com/meta-pytorch/executorch-examples)
(BSD-Lizenz, liegt jedem Release bei). Kein offizielles Release von Meta oder PyTorch.

## Automatik

Täglich prüft der Workflow `IPA bauen`, ob sich die App (`meta-pytorch/executorch-examples`, `llm/apple`)
oder der neueste ExecuTorch-Release-Branch geändert hat. Nur dann wird neu gebaut.
Baut der neueste Branch nicht, wird der von Upstream festgelegte verwendet.

Manuell: `gh workflow run build.yml -f force=true`

## Modell laden

1. Auf dem iPhone herunterladen:
   - [qwen_3_0_6b_xnnpack_8da4w.pte](https://huggingface.co/software-mansion/Qwen3-ExecuTorch/resolve/main/0_6b/xnnpack/qwen_3_0_6b_xnnpack_8da4w.pte) (ca. 520 MB)
   - [tokenizer.json](https://huggingface.co/software-mansion/Qwen3-ExecuTorch/resolve/main/tokenizer.json)
2. In der Dateien-App nach „Auf meinem iPhone → etLLM“ verschieben.
3. Die `.pte` so umbenennen, dass sie mit `qwen3` beginnt, z. B. `qwen3_model.pte`.
4. In etLLM Modell und Tokenizer auswählen.

Eigene, mit Unsloth trainierte Modelle funktionieren genauso (Export siehe Anleitung).

## Mehr Arbeitsspeicher

Die App fordert `increased-memory-limit` an. Mit kostenlosem Apple-Account bekommt sie das nicht automatisch;
[GetMoreRam](https://github.com/hugeBlack/GetMoreRam) kann es für die App-ID nachtragen. Für das 0.6B-Modell
sollte es auch ohne gehen.
