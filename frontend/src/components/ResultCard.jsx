function ResultCard({ result }) {
  if (!result) return null;

  const isReal =
    result.prediction === "Real News";

  return (
    <div
      className={`alert ${
        isReal
          ? "alert-success"
          : "alert-danger"
      } mt-4`}
    >
      <h4>
        {result.prediction}
      </h4>

      <strong>
        Confidence:
      </strong>{" "}
      {result.confidence.toFixed(2)}%
    </div>
  );
}

export default ResultCard;