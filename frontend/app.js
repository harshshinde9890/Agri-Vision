const API_BASE = "/api/market";

let currentRecords = [];
let allRecords = [];


/* =========================================================
   LOAD DASHBOARD
========================================================= */

async function loadDashboard() {

    try {

        setLoading(true);

        /*
         * Load a large number of records so that the frontend
         * has data from all states, not only the first 100.
         *
         * If your backend has a maximum limit, this should
         * eventually be replaced by server-side filtering.
         */
        const response = await fetch(
            `${API_BASE}/prices?limit=1000`
        );

        if (!response.ok) {

            throw new Error(
                `API error: ${response.status}`
            );

        }

        const data = await response.json();

        /*
         * Store all records received from backend.
         */
        allRecords = Array.isArray(data.records)
            ? data.records
            : [];

        currentRecords = [...allRecords];


        /*
         * Update dashboard statistics.
         */
        updateDashboard({
            ...data,
            records: allRecords,
            total: data.total ?? allRecords.length
        });


        /*
         * Create dropdown options.
         */
        populateFilters(allRecords);


        /*
         * Display all records.
         */
        renderTable(currentRecords);


        const tableStatus =
            document.getElementById("tableStatus");

        if (tableStatus) {

            tableStatus.innerText =
                `${currentRecords.length} records loaded`;

        }

    }

    catch (error) {

        console.error(
            "Failed to load market data:",
            error
        );

        const tableStatus =
            document.getElementById("tableStatus");

        if (tableStatus) {

            tableStatus.innerText =
                "Unable to load market data.";

        }

    }

    finally {

        setLoading(false);

    }

}


/* =========================================================
   UPDATE DASHBOARD STATISTICS
========================================================= */

function updateDashboard(data) {

    const records =
        Array.isArray(data.records)
            ? data.records
            : [];


    /*
     * TOTAL RECORDS
     */
    const totalRecords =
        document.getElementById("totalRecords");

    if (totalRecords) {

        totalRecords.innerText =
            data.total ?? records.length;

    }


    /*
     * COMMODITIES
     */
    const commodities =
        new Set(
            records
                .map(record =>
                    normalizeValue(record.commodity)
                )
                .filter(Boolean)
        );


    /*
     * MARKETS
     */
    const markets =
        new Set(
            records
                .map(record =>
                    normalizeValue(record.market)
                )
                .filter(Boolean)
        );


    /*
     * STATES
     */
    const states =
        new Set(
            records
                .map(record =>
                    normalizeValue(record.state)
                )
                .filter(Boolean)
        );


    const commodityCount =
        document.getElementById("commodityCount");

    if (commodityCount) {

        commodityCount.innerText =
            commodities.size;

    }


    const marketCount =
        document.getElementById("marketCount");

    if (marketCount) {

        marketCount.innerText =
            markets.size;

    }


    const stateCount =
        document.getElementById("stateCount");

    if (stateCount) {

        stateCount.innerText =
            states.size;

    }


    calculatePriceOverview(records);

}


/* =========================================================
   POPULATE FILTER DROPDOWNS
========================================================= */

function populateFilters(records) {

    populateStateFilter(records);

    populateDistrictFilter(records);

    populateCommodityFilter(records);

    setupFilterEvents();

}


/* =========================================================
   STATE FILTER
========================================================= */

function populateStateFilter(records) {

    const select =
        document.getElementById("stateFilter");

    if (!select) {

        console.warn(
            "stateFilter element not found"
        );

        return;

    }


    const currentValue =
        select.value;


    const states =
        [...new Set(
            records
                .map(record =>
                    normalizeValue(record.state)
                )
                .filter(Boolean)
        )]
        .sort();


    select.innerHTML =
        `<option value="">All States</option>`;


    states.forEach(state => {

        const option =
            document.createElement("option");

        option.value = state;

        option.textContent = state;

        select.appendChild(option);

    });


    /*
     * Restore previous value if it still exists.
     */
    if (
        currentValue &&
        states.includes(currentValue)
    ) {

        select.value = currentValue;

    }

}


/* =========================================================
   DISTRICT FILTER
========================================================= */

function populateDistrictFilter(records) {

    const select =
        document.getElementById("districtFilter");

    if (!select) {

        console.warn(
            "districtFilter element not found"
        );

        return;

    }


    const selectedState =
        getFilterValue("stateFilter");


    let filteredRecords =
        records;


    /*
     * If state is selected,
     * show only districts belonging to that state.
     */
    if (selectedState) {

        filteredRecords =
            records.filter(record =>
                normalizeValue(record.state) ===
                selectedState
            );

    }


    const districts =
        [...new Set(
            filteredRecords
                .map(record =>
                    normalizeValue(record.district)
                )
                .filter(Boolean)
        )]
        .sort();


    select.innerHTML =
        `<option value="">All Districts</option>`;


    districts.forEach(district => {

        const option =
            document.createElement("option");

        option.value = district;

        option.textContent = district;

        select.appendChild(option);

    });

}


/* =========================================================
   COMMODITY FILTER
========================================================= */

function populateCommodityFilter(records) {

    const select =
        document.getElementById("commodityFilter");

    if (!select) {

        console.warn(
            "commodityFilter element not found"
        );

        return;

    }


    const selectedState =
        getFilterValue("stateFilter");


    const selectedDistrict =
        getFilterValue("districtFilter");


    let filteredRecords =
        records;


    /*
     * Filter commodities based on selected state.
     */
    if (selectedState) {

        filteredRecords =
            filteredRecords.filter(record =>
                normalizeValue(record.state) ===
                selectedState
            );

    }


    /*
     * Filter commodities based on selected district.
     */
    if (selectedDistrict) {

        filteredRecords =
            filteredRecords.filter(record =>
                normalizeValue(record.district) ===
                selectedDistrict
            );

    }


    const commodities =
        [...new Set(
            filteredRecords
                .map(record =>
                    normalizeValue(record.commodity)
                )
                .filter(Boolean)
        )]
        .sort();


    select.innerHTML =
        `<option value="">All Commodities</option>`;


    commodities.forEach(commodity => {

        const option =
            document.createElement("option");

        option.value = commodity;

        option.textContent = commodity;

        select.appendChild(option);

    });

}


/* =========================================================
   FILTER EVENT SETUP
========================================================= */

function setupFilterEvents() {

    const stateFilter =
        document.getElementById("stateFilter");

    const districtFilter =
        document.getElementById("districtFilter");

    const commodityFilter =
        document.getElementById("commodityFilter");


    /*
     * STATE CHANGE
     */
    if (stateFilter) {

        stateFilter.onchange = function () {

            /*
             * Reset district and commodity.
             */
            if (districtFilter) {

                districtFilter.value = "";

            }


            if (commodityFilter) {

                commodityFilter.value = "";

            }


            /*
             * Rebuild districts for selected state.
             */
            populateDistrictFilter(
                allRecords
            );


            /*
             * Rebuild commodities.
             */
            populateCommodityFilter(
                allRecords
            );

        };

    }


    /*
     * DISTRICT CHANGE
     */
    if (districtFilter) {

        districtFilter.onchange = function () {

            /*
             * Reset commodity.
             */
            if (commodityFilter) {

                commodityFilter.value = "";

            }


            /*
             * Rebuild commodity list
             * based on state + district.
             */
            populateCommodityFilter(
                allRecords
            );

        };

    }

}


/* =========================================================
   SEARCH / APPLY FILTERS
========================================================= */

function searchPrices() {

    const state =
        getFilterValue("stateFilter");

    const district =
        getFilterValue("districtFilter");

    const commodity =
        getFilterValue("commodityFilter");

    const dateInput =
        document.getElementById("dateFilter");


    /*
     * Date is optional.
     */
    let selectedDate = "";

    if (dateInput) {

        selectedDate =
            normalizeDate(dateInput.value);

    }


    /*
     * Start with ALL database records loaded
     * into the frontend.
     */
    let filtered =
        [...allRecords];


    /*
     * STATE
     */
    if (state) {

        filtered =
            filtered.filter(record =>
                normalizeValue(record.state) ===
                state
            );

    }


    /*
     * DISTRICT
     */
    if (district) {

        filtered =
            filtered.filter(record =>
                normalizeValue(record.district) ===
                district
            );

    }


    /*
     * COMMODITY
     */
    if (commodity) {

        filtered =
            filtered.filter(record =>
                normalizeValue(record.commodity) ===
                commodity
            );

    }


    /*
     * DATE
     */
    if (selectedDate) {

        filtered =
            filtered.filter(record => {

                const recordDate =
                    normalizeDate(
                        record.arrival_date
                    );

                return recordDate === selectedDate;

            });

    }


    /*
     * Store filtered result.
     */
    currentRecords =
        filtered;


    /*
     * Render filtered table.
     */
    renderTable(
        currentRecords
    );


    /*
     * Update table status.
     */
    const tableStatus =
        document.getElementById("tableStatus");

    if (tableStatus) {

        tableStatus.innerText =
            `${filtered.length} records found`;

    }


    /*
     * Update price overview using
     * filtered records.
     */
    calculatePriceOverview(
        filtered
    );

}


/* =========================================================
   CLEAR FILTERS
========================================================= */

function clearFilters() {

    const stateFilter =
        document.getElementById("stateFilter");

    const districtFilter =
        document.getElementById("districtFilter");

    const commodityFilter =
        document.getElementById("commodityFilter");

    const dateFilter =
        document.getElementById("dateFilter");


    /*
     * Reset State.
     */
    if (stateFilter) {

        stateFilter.value = "";

    }


    /*
     * Reset District.
     */
    if (districtFilter) {

        districtFilter.value = "";

    }


    /*
     * Reset Commodity.
     */
    if (commodityFilter) {

        commodityFilter.value = "";

    }


    /*
     * Reset Date.
     */
    if (dateFilter) {

        dateFilter.value = "";

    }


    /*
     * Rebuild all dropdowns.
     */
    populateStateFilter(
        allRecords
    );

    populateDistrictFilter(
        allRecords
    );

    populateCommodityFilter(
        allRecords
    );


    /*
     * Restore ALL records.
     */
    currentRecords =
        [...allRecords];


    renderTable(
        currentRecords
    );


    const tableStatus =
        document.getElementById("tableStatus");

    if (tableStatus) {

        tableStatus.innerText =
            `${currentRecords.length} records loaded`;

    }


    /*
     * Recalculate overview.
     */
    calculatePriceOverview(
        currentRecords
    );

}


/* =========================================================
   RENDER MARKET TABLE
========================================================= */

function renderTable(records) {

    const tbody =
        document.getElementById(
            "marketTableBody"
        );


    if (!tbody) {

        return;

    }


    tbody.innerHTML = "";


    if (!records.length) {

        tbody.innerHTML = `
            <tr>
                <td colspan="9">
                    <div class="empty">
                        No market records found.
                    </div>
                </td>
            </tr>
        `;

        return;

    }


    records.forEach(record => {

        const row =
            document.createElement("tr");


        row.innerHTML = `

            <td>
                ${escapeHTML(record.state)}
            </td>

            <td>
                ${escapeHTML(record.district)}
            </td>

            <td>
                ${escapeHTML(record.market)}
            </td>

            <td>
                <strong>
                    ${escapeHTML(record.commodity)}
                </strong>
            </td>

            <td>
                ${escapeHTML(record.variety)}
            </td>

            <td>
                ${escapeHTML(record.arrival_date)}
            </td>

            <td class="price">
                ₹${formatPrice(record.min_price)}
            </td>

            <td class="price">
                ₹${formatPrice(record.max_price)}
            </td>

            <td class="price">
                ₹${formatPrice(record.modal_price)}
            </td>

        `;


        tbody.appendChild(row);

    });

}


/* =========================================================
   COMMODITY ANALYSIS
========================================================= */

function analyzeCommodity() {

    const input =
        document.getElementById(
            "analysisCommodity"
        );


    if (!input) {

        return;

    }


    const commodity =
        input.value
            .trim()
            .toLowerCase();


    if (!commodity) {

        alert(
            "Please enter a commodity."
        );

        return;

    }


    /*
     * IMPORTANT:
     * Analyze ALL loaded records,
     * not only the currently displayed
     * filtered records.
     */
    const records =
        allRecords.filter(record => {

            return normalizeValue(
                record.commodity
            )
            .toLowerCase()
            .includes(commodity);

        });


    const analysis =
        document.getElementById(
            "commodityAnalysis"
        );


    if (!analysis) {

        return;

    }


    if (!records.length) {

        analysis.innerHTML = `

            <div class="empty">

                No records found for
                <strong>
                    ${escapeHTML(commodity)}
                </strong>.

            </div>

        `;

        return;

    }


    const prices =
        records
            .map(
                record =>
                    Number(record.modal_price)
            )
            .filter(
                price =>
                    Number.isFinite(price)
            );


    if (!prices.length) {

        analysis.innerHTML = `

            <div class="empty">
                No valid price data available.
            </div>

        `;

        return;

    }


    const highest =
        records.reduce(
            (a, b) =>
                Number(a.modal_price) >
                Number(b.modal_price)
                    ? a
                    : b
        );


    const lowest =
        records.reduce(
            (a, b) =>
                Number(a.modal_price) <
                Number(b.modal_price)
                    ? a
                    : b
        );


    const average =
        prices.reduce(
            (sum, price) =>
                sum + price,
            0
        ) / prices.length;


    const difference =
        Number(highest.modal_price) -
        Number(lowest.modal_price);


    analysis.innerHTML = `

        <div class="analysis-row">

            <span>Commodity</span>

            <strong>
                ${escapeHTML(
                    highest.commodity
                )}
            </strong>

        </div>


        <div class="analysis-row">

            <span>Records analyzed</span>

            <strong>
                ${records.length}
            </strong>

        </div>


        <div class="analysis-row">

            <span>Highest price</span>

            <strong>
                ₹${formatPrice(
                    highest.modal_price
                )}
            </strong>

        </div>


        <div class="analysis-row">

            <span>Highest price market</span>

            <strong>
                ${escapeHTML(
                    highest.market
                )}
            </strong>

        </div>


        <div class="analysis-row">

            <span>Lowest price</span>

            <strong>
                ₹${formatPrice(
                    lowest.modal_price
                )}
            </strong>

        </div>


        <div class="analysis-row">

            <span>Average modal price</span>

            <strong>
                ₹${formatPrice(
                    average
                )}
            </strong>

        </div>


        <div class="analysis-row">

            <span>Price difference</span>

            <strong>
                ₹${formatPrice(
                    difference
                )}
            </strong>

        </div>

    `;


    showBestMarket(
        records
    );

}


/* =========================================================
   BEST MARKET
========================================================= */

function showBestMarket(records) {

    const bestMarket =
        document.getElementById(
            "bestMarket"
        );


    if (!bestMarket) {

        return;

    }


    if (!records.length) {

        bestMarket.innerHTML = `

            <div class="empty">
                No market selected.
            </div>

        `;

        return;

    }


    const validRecords =
        records.filter(record =>
            Number.isFinite(
                Number(record.modal_price)
            )
        );


    if (!validRecords.length) {

        bestMarket.innerHTML = `

            <div class="empty">
                No valid price data.
            </div>

        `;

        return;

    }


    const best =
        validRecords.reduce(
            (a, b) =>
                Number(a.modal_price) >
                Number(b.modal_price)
                    ? a
                    : b
        );


    bestMarket.innerHTML = `

        <h3>
            ${escapeHTML(best.market)}
        </h3>

        <p>
            ${escapeHTML(best.district)},
            ${escapeHTML(best.state)}
        </p>

        <div class="best-price">
            ₹${formatPrice(
                best.modal_price
            )}
        </div>

        <p>
            Modal price
        </p>

    `;

}


/* =========================================================
   PRICE OVERVIEW
========================================================= */

function calculatePriceOverview(records) {

    const highestElement =
        document.getElementById(
            "highestPrice"
        );

    const lowestElement =
        document.getElementById(
            "lowestPrice"
        );

    const averageElement =
        document.getElementById(
            "averagePrice"
        );


    const prices =
        records
            .map(
                record =>
                    Number(record.modal_price)
            )
            .filter(
                price =>
                    Number.isFinite(price)
            );


    if (!prices.length) {

        if (highestElement) {

            highestElement.innerText =
                "₹ -";

        }

        if (lowestElement) {

            lowestElement.innerText =
                "₹ -";

        }

        if (averageElement) {

            averageElement.innerText =
                "₹ -";

        }

        return;

    }


    const highest =
        Math.max(...prices);


    const lowest =
        Math.min(...prices);


    const average =
        prices.reduce(
            (sum, price) =>
                sum + price,
            0
        ) / prices.length;


    if (highestElement) {

        highestElement.innerText =
            `₹ ${formatPrice(highest)}`;

    }


    if (lowestElement) {

        lowestElement.innerText =
            `₹ ${formatPrice(lowest)}`;

    }


    if (averageElement) {

        averageElement.innerText =
            `₹ ${formatPrice(average)}`;

    }

}


/* =========================================================
   GET FILTER VALUE
========================================================= */

function getFilterValue(id) {

    const element =
        document.getElementById(id);


    if (!element) {

        return "";

    }


    return normalizeValue(
        element.value
    );

}


/* =========================================================
   NORMALIZE VALUE
========================================================= */

function normalizeValue(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";

    }


    return String(value)
        .trim();

}


/* =========================================================
   NORMALIZE DATE
========================================================= */

function normalizeDate(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";

    }


    let date =
        String(value)
            .trim();


    if (!date) {

        return "";

    }


    /*
     * API date:
     *
     * 16/08/2026
     *
     * HTML date:
     *
     * 2026-08-16
     */
    const slashFormat =
        date.match(
            /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/
        );


    if (slashFormat) {

        const day =
            slashFormat[1]
                .padStart(2, "0");

        const month =
            slashFormat[2]
                .padStart(2, "0");

        const year =
            slashFormat[3];


        return `${year}-${month}-${day}`;

    }


    /*
     * Already YYYY-MM-DD
     */
    const isoFormat =
        date.match(
            /^(\d{4})-(\d{1,2})-(\d{1,2})/
        );


    if (isoFormat) {

        const year =
            isoFormat[1];

        const month =
            isoFormat[2]
                .padStart(2, "0");

        const day =
            isoFormat[3]
                .padStart(2, "0");


        return `${year}-${month}-${day}`;

    }


    /*
     * Try JavaScript Date as fallback.
     */
    const parsed =
        new Date(date);


    if (!Number.isNaN(
        parsed.getTime()
    )) {

        const year =
            parsed.getFullYear();


        const month =
            String(
                parsed.getMonth() + 1
            ).padStart(2, "0");


        const day =
            String(
                parsed.getDate()
            ).padStart(2, "0");


        return `${year}-${month}-${day}`;

    }


    return date;

}


/* =========================================================
   FORMAT PRICE
========================================================= */

function formatPrice(value) {

    const number =
        Number(value);


    if (!Number.isFinite(number)) {

        return "-";

    }


    return number.toLocaleString(
        "en-IN",
        {
            maximumFractionDigits: 2
        }
    );

}


/* =========================================================
   ESCAPE HTML
========================================================= */

function escapeHTML(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";

    }


    return String(value)
        .replaceAll(
            "&",
            "&amp;"
        )
        .replaceAll(
            "<",
            "&lt;"
        )
        .replaceAll(
            ">",
            "&gt;"
        )
        .replaceAll(
            '"',
            "&quot;"
        )
        .replaceAll(
            "'",
            "&#039;"
        );

}


/* =========================================================
   LOADING BUTTON
========================================================= */

function setLoading(loading) {

    const button =
        document.getElementById(
            "refreshBtn"
        );


    if (!button) {

        return;

    }


    if (loading) {

        button.innerText =
            "⏳ Loading...";

        button.disabled = true;

    }

    else {

        button.innerText =
            "🔄 Refresh Data";

        button.disabled = false;

    }

}


/* =========================================================
   INITIAL LOAD
========================================================= */

document.addEventListener(
    "DOMContentLoaded",
    () => {

        loadDashboard();

    }
);