# CleanFin metadata repository

Copy this directory into the root of a static HTTPS repository. For GitHub, enter the raw URL to its `manifest.json` in **CleanFin → Settings → Metadata providers**. The official provider points to the equivalent URL in `poolroxjosh/CleanFin-Database`.

1. In CleanFin, select the exact movie or episode version and embedded audio track.
2. Enter the edition name and mark each mute or skip using the original preview. Check event timing on the selected cut. Mark coverage reviewed only after watching the complete title for the categories in the record.
3. Save and export the record. Put it in the provider repository, for example `movies/tmdb/<id>/theatrical-eng.json` or `television/tmdb/<episode-id>/broadcast-eng.json`.
4. Commit the exported JSON or submit it in a pull request. GitHub Actions validates records and regenerates `manifest.json` automatically on main. Do not edit the manifest manually. Advance the revision when changing a published record.

## Record paths

Use `movies/tmdb/<id>/<edition>-<language>.json` or `television/tmdb/<episode-id>/<edition>-<language>.json`. If only IMDb is available, use `movies/imdb/<id>/` or `television/imdb/<episode-id>/` instead. Use one file per compatible edition and audio language; add a distinct filename suffix for different runtimes if needed. Official records must have `coverageReviewed: true`.

To regenerate locally, install `jsonschema` and run `python3 generate_manifest.py` followed by `python3 validate.py`. The workflow can also be run manually from the Actions tab. A failed validation leaves the manifest unchanged, but does not undo a direct commit to main. Review changes through pull requests when possible.

Playback uses zero-based milliseconds on the source timeline. Start is inclusive and end is exclusive. A mute silences the selected embedded audio; a skip removes audio and video for the interval. Categories are lowercase IDs such as `language` and `violence`. Set a word family on language events so user preferences can apply to all supported variants. Store the literal word or phrase in `word` when it is available. Keep optional `label` text uncensored, short, and free of subtitle passages and private information. Audio language uses Jellyfin's track language normalized to an ISO 639-2/3 code, such as `eng`, `fra` or `spa`. Check the track language shown in CleanFin before editing the record.

Catalog matching requires at least one shared TMDB or IMDb ID. Both must agree when both are available. The audio language must match and every event must fit inside the local media. Manual lookup includes candidates within one second of the runtime for an administrator to review.

Automatic movie sync uses exact runtime and requires an unambiguous release and a single track in that audio language. Name a file `Movie (Year) - Edition.ext` with the catalog’s edition name to distinguish equal-length releases. The sync task refreshes eligible provider records when their revision advances. Admin edits and drafts take precedence over automatic downloads. Use direct HTTPS files on the manifest’s host and directory. The plugin accepts manifests up to 4 MB and records up to 1 MB.

The [manifest schema](schema/manifest.schema.json) and [record schema](schema/filtering-record.schema.json) define the file shapes. Install the Python `jsonschema` package and run `python3 validate.py` to check the schemas, file sizes, unique catalog paths, manifest consistency, and event timelines. Maintainers review the timestamps and coverage before merging. Only publish filtering metadata.
