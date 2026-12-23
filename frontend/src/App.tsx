import { useEffect, useState } from "react"

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000"

type PredictionResult = {
  message: string
  transaction_id: number
  fraud_probability: number
  prediction: string
  risk_level: string
}

type Transaction = {
  id: number
  customer_id: string
  amount: number
  channel: string
  merchant_category: string
  bank: string
  location: string
  age_group: string
  timestamp: string
  fraud_probability: number | null
  prediction: string | null
  risk_level: string | null
}

type Stats = {
  total_transactions: number
  fraud_transactions: number
  legitimate_transactions: number
  high_risk: number
  medium_risk: number
  low_risk: number
}

function App() {
  const [customerId, setCustomerId] = useState("")
  const [amount, setAmount] = useState("")
  const [channel, setChannel] = useState("Mobile")
  const [merchantCategory, setMerchantCategory] = useState("Electronics")
  const [bank, setBank] = useState("")
  const [location, setLocation] = useState("")
  const [ageGroup, setAgeGroup] = useState("25-34")
  const [timestamp, setTimestamp] = useState("")
  const [result, setResult] = useState<PredictionResult | null>(null)
  const [transactions, setTransactions] = useState<Transaction[]>([])
  const [stats, setStats] = useState<Stats | null>(null)
  const [loading, setLoading] = useState(false)
  const [riskFilter, setRiskFilter] = useState("ALL")
  const [customerSearch, setCustomerSearch] = useState("")
  const [sortBy, setSortBy] = useState("NEWEST")
  const [formError, setFormError] = useState<string | null>(null)
  const [apiError, setApiError] = useState<string | null>(null)
  const [batchFile, setBatchFile] = useState<File | null>(null)
  const [batchLoading, setBatchLoading] = useState(false)
  const [batchMessage, setBatchMessage] = useState<string | null>(null)
  const [batchError, setBatchError] = useState<string | null>(null)

  const fetchTransactions = async () => {
    const response = await fetch(`${API_BASE_URL}/transactions`)

    if (!response.ok) {
      throw new Error("Unable to load transactions")
    }

    const data = await response.json()
    setTransactions(data)
  }

  const fetchStats = async () => {
    const response = await fetch(`${API_BASE_URL}/stats`)

    if (!response.ok) {
      throw new Error("Unable to load dashboard statistics")
    }

    const data = await response.json()
    setStats(data)
  }

  const refreshDashboard = async () => {
    try {
      await Promise.all([fetchTransactions(), fetchStats()])
      setApiError(null)
    } catch (error) {
      console.error("Error loading dashboard data:", error)
      setApiError(
        "Unable to connect to the server. Make sure FastAPI and PostgreSQL are running.",
      )
    }
  }

  useEffect(() => {
    void refreshDashboard()
  }, [])

  const handleAnalyze = async () => {
    if (
      !customerId.trim() ||
      !amount ||
      !bank.trim() ||
      !location.trim() ||
      !timestamp
    ) {
      setFormError(
        "Please complete Customer ID, Amount, Bank, Location, and Transaction Time.",
      )
      return
    }

    if (!Number.isFinite(Number(amount)) || Number(amount) <= 0) {
      setFormError("Transaction Amount must be greater than zero.")
      return
    }

    setFormError(null)
    setApiError(null)
    setLoading(true)
    setResult(null)

    try {
      const response = await fetch(`${API_BASE_URL}/predict`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          customer_id: customerId,
          amount: Number(amount),
          channel,
          merchant_category: merchantCategory,
          bank,
          location,
          age_group: ageGroup,
          timestamp,
        }),
      })

      if (!response.ok) {
        throw new Error("Unable to analyze transaction")
      }

      const data = await response.json()
      setResult(data)

      await refreshDashboard()
    } catch (error) {
      console.error("Prediction error:", error)
      setApiError(
        "Unable to analyze the transaction. Make sure FastAPI and PostgreSQL are running.",
      )
    } finally {
      setLoading(false)
    }
  }

  const handleClearForm = () => {
    setCustomerId("")
    setAmount("")
    setChannel("Mobile")
    setMerchantCategory("Electronics")
    setBank("")
    setLocation("")
    setAgeGroup("25-34")
    setTimestamp("")
    setResult(null)
    setFormError(null)
    setApiError(null)
  }

  const handleDownloadSample = () => {
    const sample = [
      "customer_id,amount,channel,merchant_category,bank,location,age_group,timestamp",
      "CUST101,125000,Mobile,Electronics,GTBank,Lagos,25-34,2026-11-23T10:30",
      "CUST102,85000,Web,Retail,Access Bank,Abuja,35-44,2026-11-23T11:15",
    ].join("\n")

    const file = new Blob([sample], { type: "text/csv" })
    const fileUrl = URL.createObjectURL(file)
    const link = document.createElement("a")
    link.href = fileUrl
    link.download = "fraud-analysis-template.csv"
    link.click()
    URL.revokeObjectURL(fileUrl)
  }

  const handleBatchAnalyze = async () => {
    if (!batchFile) {
      setBatchError("Choose a CSV or Excel (.xlsx) file first.")
      return
    }

    const validFile =
      batchFile.name.toLowerCase().endsWith(".csv") ||
      batchFile.name.toLowerCase().endsWith(".xlsx")

    if (!validFile) {
      setBatchError("Upload a CSV or Excel (.xlsx) file.")
      return
    }

    setBatchError(null)
    setBatchMessage(null)
    setBatchLoading(true)

    try {
      const formData = new FormData()
      formData.append("file", batchFile)

      const response = await fetch(`${API_BASE_URL}/batch-predict`, {
        method: "POST",
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json().catch(() => null)
        throw new Error(errorData?.detail ?? "Unable to analyze the uploaded file.")
      }

      const resultsFile = await response.blob()
      const fileUrl = URL.createObjectURL(resultsFile)
      const link = document.createElement("a")
      link.href = fileUrl
      link.download = "fraud-analysis-results.csv"
      link.click()
      URL.revokeObjectURL(fileUrl)

      setBatchMessage("Analysis complete. Your results file has downloaded.")
      setBatchFile(null)
      await refreshDashboard()
    } catch (error) {
      console.error("Batch prediction error:", error)
      setBatchError(
        error instanceof Error
          ? error.message
          : "Unable to analyze the uploaded file.",
      )
    } finally {
      setBatchLoading(false)
    }
  }

  const probability = result ? result.fraud_probability * 100 : 0
  const totalTransactions = stats?.total_transactions ?? 0
  const highRisk = stats?.high_risk ?? 0
  const mediumRisk = stats?.medium_risk ?? 0
  const lowRisk = stats?.low_risk ?? 0

  const getRiskPercentage = (riskCount: number) =>
    totalTransactions > 0 ? (riskCount / totalTransactions) * 100 : 0

  const filteredTransactions = transactions
    .filter((transaction) => {
      const matchesRisk =
        riskFilter === "ALL" || transaction.risk_level === riskFilter

      const matchesCustomer = transaction.customer_id
        .toLowerCase()
        .includes(customerSearch.trim().toLowerCase())

      return matchesRisk && matchesCustomer
    })
    .sort((firstTransaction, secondTransaction) => {
      if (sortBy === "AMOUNT") {
        return secondTransaction.amount - firstTransaction.amount
      }

      if (sortBy === "PROBABILITY") {
        return (
          (secondTransaction.fraud_probability ?? -1) -
          (firstTransaction.fraud_probability ?? -1)
        )
      }

      return secondTransaction.id - firstTransaction.id
    })

  const handleExportHistory = () => {
    if (filteredTransactions.length === 0) {
      return
    }

    const escapeCsvValue = (value: string | number | null) => {
      const text = value === null ? "" : String(value)
      return `"${text.replaceAll('"', '""')}"`
    }

    const rows = filteredTransactions.map((transaction) =>
      [
        transaction.id,
        transaction.customer_id,
        transaction.amount,
        transaction.fraud_probability,
        transaction.prediction,
        transaction.risk_level,
        transaction.channel,
        transaction.merchant_category,
        transaction.bank,
        transaction.location,
        transaction.age_group,
        transaction.timestamp,
      ]
        .map(escapeCsvValue)
        .join(","),
    )

    const csv = [
      "transaction_id,customer_id,amount,fraud_probability,prediction,risk_level,channel,merchant_category,bank,location,age_group,timestamp",
      ...rows,
    ].join("\n")

    const file = new Blob([csv], { type: "text/csv" })
    const fileUrl = URL.createObjectURL(file)
    const link = document.createElement("a")
    link.href = fileUrl
    link.download = "transaction-history.csv"
    link.click()
    URL.revokeObjectURL(fileUrl)
  }

  return (
    <div className="min-h-screen bg-slate-100">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl items-center px-6 py-5">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900">
              Fraud Detection System
            </h1>

            <p className="mt-1 text-sm text-slate-500">
              AI-powered transaction risk analysis
            </p>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-6 py-8">
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-slate-900">
            Fraud Monitoring Dashboard
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Monitor transaction activity and analyze potential fraud risk.
          </p>
        </div>

        {apiError && (
          <div className="mb-8 rounded-2xl border border-red-200 bg-red-50 px-5 py-4 text-sm font-medium text-red-700">
            {apiError}
          </div>
        )}

        <section className="mb-8 rounded-2xl border border-blue-100 bg-blue-50 p-6">
          <h2 className="text-lg font-semibold text-slate-900">How It Works</h2>

          <p className="mt-1 text-sm text-slate-600">
            Analyze one transaction below, or upload a spreadsheet to analyze many at once.
          </p>

          <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-3">
            <div className="rounded-xl bg-white p-4 shadow-sm">
              <p className="text-sm font-semibold text-blue-700">1. Enter or upload</p>
              <p className="mt-2 text-sm text-slate-600">
                Complete the transaction form, or upload a CSV or Excel file.
              </p>
            </div>

            <div className="rounded-xl bg-white p-4 shadow-sm">
              <p className="text-sm font-semibold text-blue-700">2. Analyze</p>
              <p className="mt-2 text-sm text-slate-600">
                The AI assesses each transaction for possible fraud risk.
              </p>
            </div>

            <div className="rounded-xl bg-white p-4 shadow-sm">
              <p className="text-sm font-semibold text-blue-700">3. Review results</p>
              <p className="mt-2 text-sm text-slate-600">
                Check the probability, prediction, and risk level in the dashboard or results file.
              </p>
            </div>
          </div>
        </section>

        <section className="mb-8 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-slate-900">
            About the Risk Levels
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Use the risk level as a guide for how quickly a transaction should be reviewed.
          </p>

          <div className="mt-5 grid grid-cols-1 gap-4 md:grid-cols-3">
            <div className="rounded-xl border border-green-100 bg-green-50 p-4">
              <p className="text-sm font-semibold text-green-700">Low Risk</p>
              <p className="mt-2 text-sm text-green-700">
                The transaction appears to be routine activity and usually needs no immediate action.
              </p>
            </div>

            <div className="rounded-xl border border-amber-100 bg-amber-50 p-4">
              <p className="text-sm font-semibold text-amber-700">Medium Risk</p>
              <p className="mt-2 text-sm text-amber-700">
                The transaction needs attention and should be reviewed before it is approved.
              </p>
            </div>

            <div className="rounded-xl border border-red-100 bg-red-50 p-4">
              <p className="text-sm font-semibold text-red-700">High Risk</p>
              <p className="mt-2 text-sm text-red-700">
                The transaction may be fraudulent and needs immediate review or investigation.
              </p>
            </div>
          </div>
        </section>

        {highRisk > 0 && (
          <div className="mb-8 flex flex-col gap-4 rounded-2xl border border-red-200 bg-red-50 p-5 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="text-lg font-semibold text-red-900">
                High Risk Transactions Need Review
              </h2>

              <p className="mt-1 text-sm text-red-700">
                {highRisk} transaction{highRisk === 1 ? "" : "s"} currently
                classified as high risk.
              </p>
            </div>

            <span className="w-fit rounded-full bg-red-600 px-4 py-2 text-sm font-semibold text-white">
              {highRisk} High Risk
            </span>
          </div>
        )}

        <div className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <p className="text-sm font-medium text-slate-500">
              Total Transactions
            </p>

            <p className="mt-2 text-3xl font-bold text-slate-900">
              {totalTransactions}
            </p>

            <p className="mt-1 text-xs text-slate-400">
              Transactions analyzed
            </p>
          </div>

          <div className="rounded-2xl border border-red-100 bg-white p-5 shadow-sm">
            <p className="text-sm font-medium text-slate-500">
              Fraud Detected
            </p>

            <p className="mt-2 text-3xl font-bold text-red-600">
              {stats?.fraud_transactions ?? 0}
            </p>

            <p className="mt-1 text-xs text-slate-400">
              Flagged as fraudulent
            </p>
          </div>

          <div className="rounded-2xl border border-green-100 bg-white p-5 shadow-sm">
            <p className="text-sm font-medium text-slate-500">
              Legitimate
            </p>

            <p className="mt-2 text-3xl font-bold text-green-600">
              {stats?.legitimate_transactions ?? 0}
            </p>

            <p className="mt-1 text-xs text-slate-400">
              Legitimate transactions
            </p>
          </div>

          <div className="rounded-2xl border border-amber-100 bg-white p-5 shadow-sm">
            <p className="text-sm font-medium text-slate-500">
              Medium Risk
            </p>

            <p className="mt-2 text-3xl font-bold text-amber-600">
              {mediumRisk}
            </p>

            <p className="mt-1 text-xs text-slate-400">
              Transactions requiring attention
            </p>
          </div>
        </div>

        <div className="mb-8 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-5">
            <h2 className="text-lg font-semibold text-slate-900">
              Risk Distribution
            </h2>

            <p className="mt-1 text-sm text-slate-500">
              Click a risk category to filter Transaction History.
            </p>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <button
              type="button"
              onClick={() => setRiskFilter("HIGH")}
              className={`rounded-xl border border-red-100 bg-red-50 p-4 text-left transition hover:bg-red-100 focus:outline-none focus:ring-2 focus:ring-red-300 ${
                riskFilter === "HIGH" ? "ring-2 ring-red-400" : ""
              }`}
            >
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-red-700">High Risk</p>

                <span className="text-sm font-semibold text-red-600">
                  {getRiskPercentage(highRisk).toFixed(1)}%
                </span>
              </div>

              <p className="mt-2 text-3xl font-bold text-red-600">
                {highRisk}
              </p>

              <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-red-100">
                <div
                  className="h-full rounded-full bg-red-500 transition-all duration-700"
                  style={{ width: `${getRiskPercentage(highRisk)}%` }}
                />
              </div>

              <p className="mt-2 text-xs text-red-500">
                Requires immediate review
              </p>
            </button>

            <button
              type="button"
              onClick={() => setRiskFilter("MEDIUM")}
              className={`rounded-xl border border-amber-100 bg-amber-50 p-4 text-left transition hover:bg-amber-100 focus:outline-none focus:ring-2 focus:ring-amber-300 ${
                riskFilter === "MEDIUM" ? "ring-2 ring-amber-400" : ""
              }`}
            >
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-amber-700">
                  Medium Risk
                </p>

                <span className="text-sm font-semibold text-amber-600">
                  {getRiskPercentage(mediumRisk).toFixed(1)}%
                </span>
              </div>

              <p className="mt-2 text-3xl font-bold text-amber-600">
                {mediumRisk}
              </p>

              <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-amber-100">
                <div
                  className="h-full rounded-full bg-amber-500 transition-all duration-700"
                  style={{ width: `${getRiskPercentage(mediumRisk)}%` }}
                />
              </div>

              <p className="mt-2 text-xs text-amber-600">
                Requires attention
              </p>
            </button>

            <button
              type="button"
              onClick={() => setRiskFilter("LOW")}
              className={`rounded-xl border border-green-100 bg-green-50 p-4 text-left transition hover:bg-green-100 focus:outline-none focus:ring-2 focus:ring-green-300 ${
                riskFilter === "LOW" ? "ring-2 ring-green-400" : ""
              }`}
            >
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-green-700">Low Risk</p>

                <span className="text-sm font-semibold text-green-600">
                  {getRiskPercentage(lowRisk).toFixed(1)}%
                </span>
              </div>

              <p className="mt-2 text-3xl font-bold text-green-600">
                {lowRisk}
              </p>

              <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-green-100">
                <div
                  className="h-full rounded-full bg-green-500 transition-all duration-700"
                  style={{ width: `${getRiskPercentage(lowRisk)}%` }}
                />
              </div>

              <p className="mt-2 text-xs text-green-600">
                Routine activity
              </p>
            </button>
          </div>
        </div>

        <section className="mb-8 rounded-2xl border border-blue-100 bg-white p-6 shadow-sm">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <h2 className="text-lg font-semibold text-slate-900">
                Batch Spreadsheet Analysis
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                Upload up to 500 transactions in a CSV or Excel file and download the completed results.
              </p>

              <p className="mt-3 text-xs leading-5 text-slate-500">
                Required columns: customer_id, amount, channel, merchant_category, bank, location, age_group, timestamp.
              </p>
            </div>

            <button
              type="button"
              onClick={handleDownloadSample}
              className="w-fit rounded-lg border border-blue-200 bg-blue-50 px-4 py-2 text-sm font-semibold text-blue-700 transition hover:bg-blue-100"
            >
              Download Sample CSV
            </button>
          </div>

          <div className="mt-5 flex flex-col gap-3 sm:flex-row sm:items-center">
            <input
              type="file"
              accept=".csv,.xlsx"
              onChange={(event) => {
                setBatchFile(event.target.files?.[0] ?? null)
                setBatchError(null)
                setBatchMessage(null)
              }}
              className="block w-full text-sm text-slate-600 file:mr-4 file:rounded-lg file:border-0 file:bg-slate-100 file:px-4 file:py-2.5 file:text-sm file:font-semibold file:text-slate-700 hover:file:bg-slate-200 sm:max-w-md"
            />

            <button
              type="button"
              onClick={handleBatchAnalyze}
              disabled={batchLoading}
              className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-blue-400"
            >
              {batchLoading ? "Analyzing File..." : "Analyze Uploaded File"}
            </button>
          </div>

          {batchError && (
            <p className="mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
              {batchError}
            </p>
          )}

          {batchMessage && (
            <p className="mt-4 rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm font-medium text-green-700">
              {batchMessage}
            </p>
          )}
        </section>

        <div className="mb-8">
          <h2 className="mb-1 text-xl font-semibold text-slate-900">
            Transaction Analysis
          </h2>

          <p className="text-sm text-slate-500">
            Enter transaction details to evaluate potential fraud risk.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-slate-900">
                  Transaction Details
                </h3>

                <p className="mt-1 text-sm text-slate-500">
                  Provide the information required for the fraud analysis.
                </p>
              </div>

              {formError && (
                <div className="mb-5 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
                  {formError}
                </div>
              )}

              <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Customer ID
                  </label>

                  <input
                    type="text"
                    placeholder="e.g. CUST002"
                    value={customerId}
                    onChange={(e) => setCustomerId(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Transaction Amount
                  </label>

                  <input
                    type="number"
                    placeholder="e.g. 500000"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Channel
                  </label>

                  <select
                    value={channel}
                    onChange={(e) => setChannel(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  >
                    <option>Mobile</option>
                    <option>Web</option>
                    <option>POS</option>
                    <option>IB</option>
                    <option>ECOM</option>
                    <option>ATM</option>
                  </select>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Merchant Category
                  </label>

                  <select
                    value={merchantCategory}
                    onChange={(e) => setMerchantCategory(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  >
                    <option>Electronics</option>
                    <option>Retail</option>
                    <option>Transfer</option>
                    <option>Bill_Payment</option>
                    <option>Airtime</option>
                    <option>Restaurant</option>
                    <option>Fuel</option>
                    <option>Medical</option>
                    <option>Education</option>
                    <option>Grocery</option>
                    <option>Transport</option>
                    <option>Fashion</option>
                    <option>Entertainment</option>
                    <option>ATM_Withdrawal</option>
                  </select>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Bank
                  </label>

                  <input
                    type="text"
                    placeholder="e.g. GTBank"
                    value={bank}
                    onChange={(e) => setBank(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Location
                  </label>

                  <input
                    type="text"
                    placeholder="e.g. Lagos"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Age Group
                  </label>

                  <select
                    value={ageGroup}
                    onChange={(e) => setAgeGroup(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  >
                    <option>18-24</option>
                    <option>25-34</option>
                    <option>35-44</option>
                    <option>45-54</option>
                    <option>55-64</option>
                    <option>65+</option>
                  </select>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-slate-700">
                    Transaction Time
                  </label>

                  <input
                    type="datetime-local"
                    value={timestamp}
                    onChange={(e) => setTimestamp(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />
                </div>
              </div>

              <div className="mt-6 grid grid-cols-1 gap-3 sm:grid-cols-2">
                <button
                  onClick={handleAnalyze}
                  disabled={loading}
                  className="rounded-lg bg-blue-600 px-6 py-3.5 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-blue-400"
                >
                  {loading
                    ? "Analyzing Transaction..."
                    : "Analyze Transaction"}
                </button>

                <button
                  onClick={handleClearForm}
                  disabled={loading}
                  className="rounded-lg border border-slate-300 bg-white px-6 py-3.5 font-semibold text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  Clear Form
                </button>
              </div>
            </div>
          </div>

          <div>
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
              <h3 className="text-lg font-semibold text-slate-900">
                Analysis Result
              </h3>

              <p className="mt-1 text-sm text-slate-500">
                The latest transaction assessment will appear here.
              </p>

              {!result && (
                <div className="mt-8 rounded-xl border border-dashed border-slate-300 bg-slate-50 p-8 text-center">
                  <p className="text-sm font-medium text-slate-600">
                    No transaction analyzed yet
                  </p>

                  <p className="mt-1 text-xs text-slate-400">
                    Submit a transaction to view the AI prediction.
                  </p>
                </div>
              )}

              {result && (
                <div className="mt-6 space-y-5">
                  <div className="rounded-xl bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
                      Fraud Probability
                    </p>

                    <p className="mt-2 text-3xl font-bold text-slate-900">
                      {probability.toFixed(1)}%
                    </p>

                    <div className="mt-4 h-3 w-full overflow-hidden rounded-full bg-slate-200">
                      <div
                        className={`h-full rounded-full transition-all duration-700 ${
                          probability >= 70
                            ? "bg-red-500"
                            : probability >= 12
                              ? "bg-amber-500"
                              : "bg-green-500"
                        }`}
                        style={{
                          width: `${Math.min(probability, 100)}%`,
                        }}
                      />
                    </div>

                    <div className="mt-2 flex justify-between text-xs text-slate-400">
                      <span>0%</span>
                      <span>50%</span>
                      <span>100%</span>
                    </div>
                  </div>

                  <div className="rounded-xl bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
                      Prediction
                    </p>

                    <p
                      className={`mt-2 text-xl font-bold ${
                        result.prediction === "FRAUD"
                          ? "text-red-600"
                          : "text-green-600"
                      }`}
                    >
                      {result.prediction}
                    </p>
                  </div>

                  <div className="rounded-xl bg-slate-50 p-4">
                    <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
                      Risk Level
                    </p>

                    <p
                      className={`mt-2 text-xl font-bold ${
                        result.risk_level === "HIGH"
                          ? "text-red-600"
                          : result.risk_level === "MEDIUM"
                            ? "text-amber-600"
                            : "text-green-600"
                      }`}
                    >
                      {result.risk_level}
                    </p>
                  </div>

                  <div className="border-t border-slate-200 pt-4">
                    <p className="text-xs text-slate-500">
                      Transaction ID
                    </p>

                    <p className="mt-1 font-semibold text-slate-900">
                      #{result.transaction_id}
                    </p>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="mt-8 rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="flex flex-col gap-4 border-b border-slate-200 px-6 py-5 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h3 className="text-lg font-semibold text-slate-900">
                Transaction History
              </h3>

              <p className="mt-1 text-sm text-slate-500">
                Recently analyzed transactions.
              </p>
            </div>

            <div className="w-full sm:w-auto">
              <label
                htmlFor="customer-search"
                className="mb-1 block text-xs font-medium text-slate-500"
              >
                Search Customer ID
              </label>

              <input
                id="customer-search"
                type="search"
                placeholder="e.g. CUST050"
                value={customerSearch}
                onChange={(e) => setCustomerSearch(e.target.value)}
                className="mb-3 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100 sm:w-52"
              />

              <label
                htmlFor="transaction-sort"
                className="mb-1 block text-xs font-medium text-slate-500"
              >
                Sort By
              </label>

              <select
                id="transaction-sort"
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value)}
                className="mb-3 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100 sm:w-52"
              >
                <option value="NEWEST">Newest First</option>
                <option value="AMOUNT">Highest Amount</option>
                <option value="PROBABILITY">Highest Probability</option>
              </select>

              <p className="mb-1 text-right text-xs font-medium text-slate-500">
                Showing {filteredTransactions.length} of {transactions.length}{" "}
                transaction{transactions.length === 1 ? "" : "s"}
              </p>

              <label
                htmlFor="risk-filter"
                className="mb-1 block text-xs font-medium text-slate-500"
              >
                Filter by Risk
              </label>

              <select
                id="risk-filter"
                value={riskFilter}
                onChange={(e) => setRiskFilter(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium text-slate-700 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              >
                <option value="ALL">All Risks</option>
                <option value="HIGH">High Risk</option>
                <option value="MEDIUM">Medium Risk</option>
                <option value="LOW">Low Risk</option>
              </select>

              <button
                type="button"
                onClick={handleExportHistory}
                disabled={filteredTransactions.length === 0}
                className="mt-3 w-full rounded-lg border border-blue-200 bg-blue-50 px-3 py-2 text-sm font-semibold text-blue-700 transition hover:bg-blue-100 disabled:cursor-not-allowed disabled:border-slate-200 disabled:bg-slate-100 disabled:text-slate-400"
              >
                Export Showing Results (CSV)
              </button>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    ID
                  </th>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Customer
                  </th>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Amount
                  </th>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Probability
                  </th>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Prediction
                  </th>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Risk
                  </th>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Channel
                  </th>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Category
                  </th>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Location
                  </th>
                  <th className="px-6 py-4 text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Time
                  </th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100">
                {filteredTransactions.map((transaction) => (
                  <tr
                    key={transaction.id}
                    className="transition hover:bg-slate-50"
                  >
                    <td className="px-6 py-4 text-sm font-semibold text-slate-900">
                      #{transaction.id}
                    </td>
                    <td className="px-6 py-4 text-sm text-slate-700">
                      {transaction.customer_id}
                    </td>
                    <td className="px-6 py-4 text-sm font-medium text-slate-900">
                      ₦{transaction.amount.toLocaleString()}
                    </td>
                    <td className="px-6 py-4 text-sm font-medium text-slate-900">
                      {transaction.fraud_probability !== null
                        ? `${(transaction.fraud_probability * 100).toFixed(1)}%`
                        : "—"}
                    </td>
                    <td className="px-6 py-4 text-sm font-semibold">
                      <span
                        className={
                          transaction.prediction === "FRAUD"
                            ? "text-red-600"
                            : transaction.prediction === "LEGITIMATE"
                              ? "text-green-600"
                              : "text-slate-400"
                        }
                      >
                        {transaction.prediction ?? "—"}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm font-semibold">
                      <span
                        className={
                          transaction.risk_level === "HIGH"
                            ? "text-red-600"
                            : transaction.risk_level === "MEDIUM"
                              ? "text-amber-600"
                              : transaction.risk_level === "LOW"
                                ? "text-green-600"
                                : "text-slate-400"
                        }
                      >
                        {transaction.risk_level ?? "—"}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm text-slate-700">
                      {transaction.channel}
                    </td>
                    <td className="px-6 py-4 text-sm text-slate-700">
                      {transaction.merchant_category}
                    </td>
                    <td className="px-6 py-4 text-sm text-slate-700">
                      {transaction.location}
                    </td>
                    <td className="px-6 py-4 text-sm text-slate-500">
                      {new Date(transaction.timestamp).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {filteredTransactions.length === 0 && (
            <div className="px-6 py-10 text-center">
              <p className="text-sm text-slate-500">
                {riskFilter === "ALL"
                  ? "No transactions found."
                  : `No ${riskFilter.toLowerCase()} risk transactions found.`}
              </p>
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

export default App
