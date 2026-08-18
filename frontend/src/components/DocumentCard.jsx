import { Link } from "react-router-dom";

function DocumentCard({ document }) {

    return (

        <div className="document-card">

            <h3>

                📄 {document.pdf_name}

            </h3>

            <p>

                <strong>ID:</strong> {document.document_id}

            </p>

            <p>

                <strong>Pages:</strong> {document.page_count}

            </p>

            <p>

                <strong>Status:</strong> {document.status}

            </p>

            <Link

                to={`/viewer/${document.document_id}`}

                className="open-btn"

            >

                Open

            </Link>

        </div>

    );

}

export default DocumentCard;