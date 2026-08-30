class OverviewService:

    def get_overview(self, business_id):

        return {

            "business_name": "Emma Demo Workspace",

            "greeting": "Good Morning",

            "user": "Bilal",

            "briefing": [

                "3 appointments need confirmation.",

                "Revenue is projected to increase today.",

                "Two customers haven't returned recently.",

                "One staff member is fully booked."

            ],

            "stats": {

                "revenue": "$3,240",

                "customers": 142,

                "appointments": 18,

                "ai_actions": 6

            }

        }