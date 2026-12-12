# Whisp FAQs

## Getting Started

### Where can I find a demo?

A short demo video is available on YouTube: [Open Foris Whisp - Demo](https://youtu.be/S_FGZk9ovrc)

### Is Whisp free to use, and do I need a formal agreement with the FAO?

Yes. Whisp is free and open-source, including the Whisp App/API and the QGIS plugin. Whisp is released under the [MIT License](./legal/license), which allows commercial use. Use of the API is governed by our [Terms of Service](./legal/terms-of-service). Credit is appreciated but not currently required by the license; this may change in the future.

The data layers used in the analysis can come from third-party providers, each with its own terms. They are listed with their sources in the [layers description](https://github.com/forestdatapartnership/whisp/blob/main/layers_description.md); please check the providers' terms on commercial use and attribution.

Generally, your organization does **not need a formal agreement** with the FAO to integrate Whisp.

Whisp is designed as a part of a **Digital Public Infrastructure** to be highly interoperable, allowing any user to make calls to its API from their own software.

If your organization’s internal policies require a specific formal document, you should reach out to the Whisp team through the [form](https://docs.google.com/forms/d/e/1FAIpQLSfzYtZtlgNESkYGohDUcd-qu2xSL8Eth5UjxeVPo8BEgdaVDQ/viewform) to discuss your requirements.

### Do I need a Google Earth Engine (GEE) account?

No, a GEE account is **not required** to use the Whisp App/API or QGIS plugin. However, you will need to use your own GEE credentials if you run analyses using the [Python notebooks](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks).

If you have a GEE account, including a commercial one, you can choose to have the Whisp API run your analyses on it by sending your GEE credentials in the request headers. See the [API documentation](/api/docs) for details.

### What are the advantages of Whisp compared to other tools?

Whisp is free and open-source. It combines multiple datasets rather than relying on a single source, using a “convergence of evidence” approach to assess the risk of non-compliance. The methodology, code (available on GitHub) and input datasets are transparent and publicly available. Users can adapt the Whisp API to their needs and contribute improvements. Whisp also supports collaboration with countries to integrate national datasets.

## Data Input & Processing

### What kinds of geometries can Whisp process? What format is required?

Whisp accepts polygon and point geometries as GeoJSON, WKT or GeoIDs. The web app also lets you draw geometries, and accepts WKT as a `.txt` file.

### Are multipart features allowed in my input data?

MultiPoint features are split into one row per point. A MultiPolygon is analysed as one plot (one row), but each of its parts counts toward the geometry limit.

To avoid unexpected results, we recommend splitting multipart features into single parts before using Whisp. Tools such as GeoRoots can help prepare and clean your data: [https://georoots.eu/](https://georoots.eu/)

### What projection should my input data use?

The web app and API accept only EPSG:4326 and reject other coordinate systems, so convert your data to EPSG:4326 before uploading. The Python package reprojects files that declare another coordinate system.

### Can I keep my input data attributes (e.g. columns/properties) in the output?

Support for preserving input attributes in the API is currently under development. In the meantime, this functionality is available through the QGIS plugin.

Note: if MultiPoint features are present, unique IDs in your input may no longer remain unique after processing.

### What are the Whisp API usage limits?

Whisp enforces capacity limits to ensure fast and fair access for all users:

- Each account can run a limited number of analyses at once.
- Each API key can send a limited number of requests per minute.
- Geometries per request and timeouts differ between synchronous (`async=false`) and asynchronous (`async=true`) mode.
- Request size and plot area are also limited.
- The current values are published at [/api/config](/api/config).

*Note: If you use Whisp Python notebooks with your own Google Earth Engine account, fixed geometry limits do not apply.*

### How do I process datasets with more than the geometry limit per request?

You can split large datasets into smaller chunks, each within the geometry limit listed at [/api/config](/api/config), and submit them sequentially using the Whisp web app or an API client like Postman.

For very large datasets processed on a regular basis, we recommend reaching out to the Whisp team to discuss options — including assisted onboarding to the [Python notebooks](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks), which have no fixed geometry limit and run with your own Google Earth Engine credentials.

### Why is my analysis taking longer, and how can I speed it up?

During peak times, shared public queues can slow down processing. You can bypass the shared queue by passing your Google Earth Engine credentials in the request headers, routing your analysis to a less congested queue (details in the [API Documentation](/api/docs)).

### How does Whisp ensure reliable results when the input layers have different resolutions?

Whisp samples all layers at 10m resolution, matching the finest-resolution datasets in the stack (10m × 10m pixels). This happens on the fly in the zonal statistics step in GEE, by setting the scale parameter to 10 in reduceRegions. Lower-resolution layers (e.g. 30m Hansen) are read at every 10m sample point, so their pixel values get repeated across the relevant cells.

There will of course be some small differences compared to using each layer at its native resolution, but these are typically negligible (<1%). It is a trade-off for speed and performance. We would be happy to receive feedback if this approach is not acceptable for your use case.

## Integration & Customization

### Can I use Whisp in other GIS software?

Whisp can be used directly in QGIS through the dedicated [QGIS plugin](https://github.com/forestdatapartnership/whisp-plugin). You can also import results as GeoJSON, or points from the centroids, or plots using the geometry attributes in the output.

### How can I modify the Whisp code?

The Whisp code is open source, and all of its components can be modified. Their repositories are listed under GitHub in Resources.

### Can I add my own data to Whisp?

Yes. You can either request the inclusion of new datasets or integrate your own data using the Python notebooks. More information is available in the GitHub documentation (‘adding data to Whisp’) [here](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_add_data).

### How can we amend the Whisp decision tree?

You can customize the source datasets and decision tree using the [Python notebooks](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_notebooks). You can also implement your own decision tree with simple Excel files on top of the Whisp zonal statistics. Please suggest improvements via [GitHub issues](https://github.com/forestdatapartnership/whisp/issues).

### How do I integrate Whisp into my tool? (API)

Whisp provides a REST API that accepts geometries in GeoJSON, WKT or GeoID format and returns per-feature risk indicators. Full interactive API documentation is available at [/api/docs](/api/docs).

To get started:

- Get an API key — Sign in, open **API Keys** in the user menu and press **Regenerate** (or **Generate key** if you have no key yet). Copy it right away, as it is shown only once, and include it as `X-API-KEY` in the header of every request
- Choose your input format — Submit geometries either as a GeoJSON FeatureCollection via `POST /api/submit/geojson`, as a WKT string via `POST /api/submit/wkt`, or as GeoIDs via `POST /api/submit/geo-ids`
- Choose your processing mode — Set `async=true` in analysisOptions for background processing (recommended for larger batches and production workloads), or `async=false` for an immediate response
- Poll for results — For asynchronous requests, use the token and statusUrl returned in the response to check progress via `GET /api/status/{token}` until the status is analysis_completed

Default rate limits apply per API key; contact the Whisp team if your use case requires higher limits. The source code is open and can be self-hosted with your own Google Earth Engine credentials.

### Can I link Whisp to cadaster data?

Yes, indirectly. Whisp does not connect to cadaster systems directly, but you can link your cadaster data to Whisp results through the `externalIdColumn` field in analysisOptions to reference the property name in your GeoJSON that contains your cadaster parcel identifier. Whisp will include that identifier in the results, allowing you to directly join the risk analysis output back to your cadaster records.

### Can I use high-resolution drone imagery or local land-tenure maps as a custom layer for my risk assessment?

Yes. You can include custom spatial layers (drone imagery, land-tenure maps, or any other rasterised dataset) alongside the Whisp stack and modify the decision trees in the notebooks to produce a custom risk analysis. The layer needs to be uploaded to GEE as a GeoTIFF image asset and formatted as a binary layer (pixel values of 0 or 1, where 1 marks the presence of the feature). You'll also need a GEE Cloud Project (registered for commercial use if it's for trade-related compliance) and some Python and GEE experience.

We are extending this flexibility to the web app and API so the barriers are lower in future.

### Is there a way to identify whether Whisp's results derive from the FAO standard analysis or from a modified version of its code, as it is an open-source solution?

Currently the only way to run a modified Whisp analysis is via the notebook pathway, and there's no flag in the output to say whether a standard or customised run was used. As the modification capability is extended to the web app and API, we are looking to add a flag column (or similar) so that the standard vs custom status is visible in the output. It is not possible to rule out people tampering with results, at least not in the open and widely used data formats used in Whisp. If another party were checking the results however, they could rerun a standard analysis and see if the results are the same.

## Data Security & Privacy

### Is my data safe?

Yes. Whisp uses FAO single sign-on, so Whisp never stores your SSO password. JWT tokens are stored in HttpOnly, Secure and SameSite=Strict cookies, the API applies rate limiting, and no tracking or advertising cookies are used.

Geometries are stored temporarily on the server filesystem, but are not permanently saved. Temporary files are automatically deleted, in line with FAO's [Data Protection and Privacy Notice](https://www.fao.org/contact-us/data-protection-and-privacy/en/), and are named by a random identifier (UUID). Only geometry coordinates and technical parameters (e.g. nationalCodes, unitType) are sent to Google Earth Engine (GEE) — never user IDs, emails, IPs, or API keys. GEE acts purely as a computation engine and does not store any WHISP user personal data. The geospatial analysis runs entirely server-side, and the frontend does not communicate directly with Google Earth Engine (GEE). Map backgrounds are loaded by your browser directly from Google, CARTO and OpenStreetMap, which receive your IP address and the map area you view. For further information, please review [GEE Data Separation](./legal/gee-data-separation).

### Are my request calls in the API logged in any way?

Yes, but only operational metadata is recorded. Each request creates a job record with:

- Request type (`ui` or `api`)
- Your account and the API key used
- IP address
- API version and endpoint
- Analysis options
- Feature count, areas and vertex counts, processing status and error messages
- Timestamps

Your geometries are not logged in the database. IP addresses are automatically anonymised (nullified) after a configurable retention period, in line with FAO's [Data Protection and Privacy Notice](https://www.fao.org/contact-us/data-protection-and-privacy/en/). Application logs record failed requests (IP address, method, path and status code) and each analysis with its job, account and API key IDs, for debugging and security, and are kept for a limited period.

## Results, Datasets & Risk Assessment

### Where can I find the output columns and the datasets used in the analysis?

The output columns, their source datasets and the fields the risk decision trees use are listed per field at [result fields](./docs/reference/result-fields). Dataset descriptions and preprocessing steps are in the [layers description](https://github.com/forestdatapartnership/whisp/blob/main/layers_description.md), which also lists the datasets in the default configuration. In the Whisp App, open **Select fields** and choose **Risk Only** to show only the fields the decision trees use.

### How do I interpret the output CSV file (e.g. pcrop, acrop, and timber risk)?

The GitHub [README file](https://github.com/forestdatapartnership/whisp?tab=readme-ov-file#whisp_datasets) provides guidance on interpreting output fields and risk classifications.

### Do I need a license to use Power BI or Tableau?

**No, you do not need a license; both offer free versions, but they have different restrictions on data privacy and sharing:**

- **Power BI:** The software is free to download and use, and you can build reports and dashboards and share the Power BI file with anyone. You need a paid license however to share interactive reports securely or publicly online, or via SharePoint for example.
- **Tableau Public:** The software is free to download and use either online or locally on your machine, but it is designed to automatically publish your work online to the public, so anyone can see your dashboard. While you can restrict the downloading of the raw data, the visualisation is public. You must buy a license to keep your data private.
- **Tableau Desktop Free Edition:** The software is free to download and use, and you can create unlimited visualizations on your local machine, without the ability to share.

**Summary:** For private data, use free Power BI or Tableau Desktop Free Edition locally. For public data or online sharing, use Tableau Public, or a paid Power BI subscription.

### Will risk assessment outputs change over time as new datasets are updated on Whisp?

Yes. Results may change as underlying datasets are updated or improved. This helps ensure assessments remain as accurate and up to date as possible.

### What is Whisp Map?

Whisp Map is the interactive web map interface of Open Foris Whisp. It allows users to visualize, explore, and analyse plot-level information and risk assessment results directly on a map using multiple geospatial datasets related to forests, land use, commodities, and deforestation. [Access Whisp Map](https://whisp.earthmap.org/?map=%7B%22center%22%3A%7B%22lat%22%3A7%2C%22lng%22%3A4%7D%2C%22zoom%22%3A3%2C%22mapType%22%3A%22satellite%22%7D)

### Is there a way to explain Whisp risk classifications, such as “high risk”, to farmers in the field?

Yes. Whisp Map already includes a beta AI-assisted explanation feature designed to help users better understand risk classifications in simple, user-friendly language. The solution is currently being further developed to provide clearer contextual explanations of identified risks and the datasets contributing to the assessment.

### Are risk assessment results available per commodity?

| Risk Assessment Column | Commodity | Description |
|---|---|---|
| `risk_pcrop` | Coffee, cocoa, rubber, oil palm | Perennial crop deforestation risk |
| `risk_acrop` | Soy | Annual crop deforestation risk |
| `risk_cattle` | Cattle | Cattle-driven deforestation risk (coming soon) |
| `risk_timber` | Timber | Timber deforestation and degradation risk |

You can analyze multiple commodities together and then select the risk column for that commodity, or filter results by commodity as needed.

### What is the specific difference between a 'high risk' result and a 'more info needed' result on the dashboard?

In short, the difference is evidence of tree loss after 2020. The longer version gives some context to this:

**'High risk'** means evidence of tree loss on the plot after end-2020, consistent with deforestation under regulations like the EUDR.

A plot reaches **'low risk'** via one of three paths: no tree cover at end-2020, a commodity dataset detects crop production at end-2020, or (PCrop only) a pre-2020 disturbance suggests the plantation was established before the cutoff.

**'More info needed'** is what's left when none of those fire: tree cover present, no commodity detected, no disturbance either side of 2020. The plot might be legitimate agroforestry (recognised as not-forest for EUDR for example), natural forest, or undetected clearance. It's a request for evidence, not a rejection.

### How can I improve Whisp’s convergence of evidence?

We're open to suggestions, including useful datasets to add or ways to improve the decision trees. The decision trees and risk indicators are pointers as to where the evidence may suggest risk, but there are many ways to interpret it. On that note, the table of zonal statistics for each dataset is itself an important resource: with the right understanding of it, a user can build their own risk analysis and evidence for compliance.

### Can we audit our own sourcing areas with public, verifiable data?

Yes. Whisp's analysis runs entirely on publicly available datasets (e.g. JRC TMF, Hansen Global Forest Change, RADD alerts, FDaP commodity maps), and the processing code is open source. Anyone with the input plot geometries can rerun the same analysis and reproduce the results. The list of underlying datasets is [here](./docs/reference/result-fields), so a third party auditing the sourcing can verify each result against the same evidence base.

### What forest definition is applied in Whisp's analysis?

Whisp applies the [FAO](https://www.fao.org/4/y1997e/y1997e1m.htm#:~:text=Forest%20includes%20natural%20forests%20and,trees%20planted%20in%20agroforestry%20systems.) forest definition, as used in the EU Deforestation Regulation (EUDR):

- Minimum area: 0.5 hectares
- Tree height: at least 5 meters at maturity
- Canopy cover: more than 10% of the land (or equivalent stocking level)

This is consistent with the definition used in the JRC EUFO global forest layer.

### Why are we using the datasets that we have? Who decided to include them?

Whisp aims to include any global or regional datasets that cover relevant time periods, areas, and resolutions, and that are useful for assessing deforestation or commodity-related risk. Users can request datasets by logging an issue here [Issues · forestdatapartnership/whisp · GitHub](https://github.com/forestdatapartnership/whisp/issues).

National datasets can also be added through dialogue with countries and national partners, where they help complement the global layers.

In terms of which datasets are actively used, some are kept in the output tables for transparency or reanalysis, even if they are not used in the default risk decision trees. This may be because they showed high commission error (i.e., could create false positives), or were intended mainly as contextual layers. Dataset inclusion, especially in the risk decision trees, is decided by the Whisp team, and we are actively working towards a more transparent approach.

### How accurate are the commodity layers in Whisp?

Accuracy depends on the original data source. Users should consult the data list and associated metadata to see if data products have been systematically validated.

## Deforestation-free Regulations Compliance, Governance & Support

### Can I use the Whisp report as a certificate of deforestation-free supply chain?

You can use Whisp to support due diligence reports, but there is no certification involved. Compliance with the EUDR falls solely within the responsibility of competent authorities within the EU member states.

### Is Whisp endorsed by the European Commission?

Whisp is mentioned as one of the tools that can be used to support due diligence, specifically in question 9.10.6 (page 92) of the 5th [FAQ on EUDR implementation](https://environment.ec.europa.eu/publications/faq-eudr-implementation_en) as an example of how Geographic Information Systems can be used to intersect point or polygon data with spatially explicit information in maps.

### Who can I contact if I encounter an error message?

Please feel free to get in touch with us directly via the [contact form](https://docs.google.com/forms/d/e/1FAIpQLSfzYtZtlgNESkYGohDUcd-qu2xSL8Eth5UjxeVPo8BEgdaVDQ/viewform) or report issues via the [GitHub issues page](https://github.com/forestdatapartnership/whisp-app/issues).

## Resources

**GitHub**

- [Whisp API](https://github.com/forestdatapartnership/whisp-app)
- [Whisp library](https://github.com/forestdatapartnership/whisp)
- [Whisp QGIS Plugin](https://github.com/forestdatapartnership/whisp-plugin)

**Manuals & Guides**

- [Whisp Demo: 28th INA Lunchbreak 2024](https://www.nachhaltige-agrarlieferketten.org/en/events/ina-lunchbreak-on-supply-chain-due-diligence-act-part-28)

**Materials & Resources**

- [Towards a digital public infrastructure for deforestation-related trade regulations](https://www.youtube.com/watch?v=qz-1ni7mE2E)
- [Vers une infrastructure publique numérique pour régulations commerciales liées à la déforestation](https://www.youtube.com/watch?v=xuKSsIjqVGY)
- [Hacia una infraestructura pública digital para las regulaciones relacionadas con la deforestación](https://www.youtube.com/watch?v=1vflHCm8fLQ)
- [FAO site: Forest Monitoring for Transparent Supply Chains](https://www.fao.org/transparent-supply-chains/en)
- [Towards a digital public infrastructure for deforestation-related trade regulations](https://openknowledge.fao.org/items/e9284dc7-4b19-4f9c-b3e1-e6c142585865)
