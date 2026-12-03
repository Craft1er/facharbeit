/**
 * Welcome to Cloudflare Workers! This is your first worker.
 *
 * - Run "npm run dev" in your terminal to start a development server
 * - Open a browser tab at http://localhost:8787/ to see your worker in action
 * - Run "npm run deploy" to publish your worker
 *
 * Learn more at https://developers.cloudflare.com/workers/
 */

async function getVPlan(env) { // function to retrieve the substitution plan from Stundenplan24

    const now = new Date(); // get the current date
    const tmrw = new Date(now); // create a copy of the current date
    tmrw.setDate(now.getDate() + 1); // set the date to tomorrow

    const wday = tmrw.getDay(); // get the weekday (0 = Sunday, 6 = Saturday)

    if (wday === 0) { // check if tomorrow is Sunday
        tmrw.setDate(tmrw.getDate() + 1); // move the date to Monday
    } else if (wday === 6) { // check if tomorrow is Saturday
        tmrw.setDate(tmrw.getDate() + 2); // move the date to Monday
    }

    const year = tmrw.getFullYear(); // get the year of the requested date
    const month = String(tmrw.getMonth() + 1).padStart(2, "0"); // get the month and add a leading zero if necessary
    const day = String(tmrw.getDate()).padStart(2, "0"); // get the day and add a leading zero if necessary

    const url = `https://www.stundenplan24.de/10144801/vplan/vdaten/VplanKl${year}${month}${day}.xml`; // construct the URL for the XML file using the requested date

    const response = await fetch(url, { // send an HTTP request to Stundenplan24
        headers: {
            "Authorization": "Basic " + btoa(
                env.VPLAN_USERNAME + ":" + env.VPLAN_PASSWORD
            )
        }
    });

    if (!response.ok) { // check if the HTTP request was successful
        throw new Error(`HTTP ${response.status}: XML konnte nicht abgerufen werden`); // throw an error if the XML file could not be retrieved
    }

    return await response.text(); // return the XML content as a text string
}


export default {

    async fetch(request, env, ctx) { // handle incoming HTTP requests to the Worker

        try {
            const xmlText = await getVPlan(env); // retrieve the latest substitution plan

            return new Response(xmlText, { // return the XML content as an HTTP response
                headers: {
                    "Content-Type": "application/xml; charset=utf-8", // specify that the response contains XML data
                    "Access-Control-Allow-Origin": "*" // allow requests from any origin (CORS)
                }
            });

        } catch (error) { // handle errors that occur while retrieving the XML file
            return new Response(error.message, { // return the error message
                status: 500 // set the HTTP status code to indicate a server error
            });
        }
    },


    async scheduled(controller, env, ctx) { // function executed automatically by a scheduled Cron Trigger

        try {
            const xmlText = await getVPlan(env); // retrieve the latest substitution plan

            console.log("Vertretungsplan erfolgreich abgerufen!"); // log a success message
            console.log("XML-Größe:", xmlText.length, "Zeichen"); // log the size of the retrieved XML content

        } catch (error) {
            console.error("Fehler beim Aktualisieren:", error); // log an error if the scheduled update fails
        }
    }

};