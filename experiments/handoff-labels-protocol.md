# H2d — can naming an omitted field prevent false recovery?

In H2c the JSON receivers substituted the confirmed 13:20 for a missing proposal in both twin histories. The MCL receivers abstained. The JSON packet called the field simply “time”, while MCL receivers were told their first field means confirmed time. Format and semantic cues varied together.

Keep the exact two H2c JSON packets and proposal question. Cross generic `time` versus descriptive `confirmed` with omission versus addition of one decoding sentence identifying the field as confirmed. Rename only the key. Retain the two original generic/no-help observations. Obtain two new independent receiver calls per other variant. The base and twin still contain identical bytes within every variant. The parent histories have different true proposals. No encoder or retrieval is run. Categorize raw answers as unsupported 13:20, explicit UNKNOWN, other incorrect, or accidental recovery. With no proposal evidence, UNKNOWN is the justified response, and an apparent recovery remains unsupported.

Prediction: an explicit name or a decoding sentence will reduce unsupported substitution. Six new samples are a diagnostic, with the original control collected earlier. No variant can restore an omitted fact. The next coverage experiment must actually encode or retrieve that fact.
