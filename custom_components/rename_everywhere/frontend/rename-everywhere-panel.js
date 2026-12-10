var Pe=Object.defineProperty;var Me=Object.getOwnPropertyDescriptor;var g=(a,n,e,t)=>{for(var i=t>1?void 0:t?Me(n,e):n,s=a.length-1,r;s>=0;s--)(r=a[s])&&(i=(t?r(n,e,i):r(i))||i);return t&&i&&Pe(n,e,i),i};var U=globalThis,L=U.ShadowRoot&&(U.ShadyCSS===void 0||U.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,J=Symbol(),de=new WeakMap,T=class{constructor(n,e,t){if(this._$cssResult$=!0,t!==J)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=n,this.t=e}get styleSheet(){let n=this.o,e=this.t;if(L&&n===void 0){let t=e!==void 0&&e.length===1;t&&(n=de.get(e)),n===void 0&&((this.o=n=new CSSStyleSheet).replaceSync(this.cssText),t&&de.set(e,n))}return n}toString(){return this.cssText}},ce=a=>new T(typeof a=="string"?a:a+"",void 0,J),G=(a,...n)=>{let e=a.length===1?a[0]:n.reduce((t,i,s)=>t+(r=>{if(r._$cssResult$===!0)return r.cssText;if(typeof r=="number")return r;throw Error("Value passed to 'css' function must be a 'css' function result: "+r+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+a[s+1],a[0]);return new T(e,a,J)},he=(a,n)=>{if(L)a.adoptedStyleSheets=n.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of n){let t=document.createElement("style"),i=U.litNonce;i!==void 0&&t.setAttribute("nonce",i),t.textContent=e.cssText,a.appendChild(t)}},Z=L?a=>a:a=>a instanceof CSSStyleSheet?(n=>{let e="";for(let t of n.cssRules)e+=t.cssText;return ce(e)})(a):a;var{is:He,defineProperty:Ne,getOwnPropertyDescriptor:Oe,getOwnPropertyNames:je,getOwnPropertySymbols:ze,getPrototypeOf:Ue}=Object,B=globalThis,pe=B.trustedTypes,Le=pe?pe.emptyScript:"",Be=B.reactiveElementPolyfillSupport,C=(a,n)=>a,R={toAttribute(a,n){switch(n){case Boolean:a=a?Le:null;break;case Object:case Array:a=a==null?a:JSON.stringify(a)}return a},fromAttribute(a,n){let e=a;switch(n){case Boolean:e=a!==null;break;case Number:e=a===null?null:Number(a);break;case Object:case Array:try{e=JSON.parse(a)}catch{e=null}}return e}},q=(a,n)=>!He(a,n),ue={attribute:!0,type:String,converter:R,reflect:!1,useDefault:!1,hasChanged:q};Symbol.metadata??=Symbol("metadata"),B.litPropertyMetadata??=new WeakMap;var b=class extends HTMLElement{static addInitializer(n){this._$Ei(),(this.l??=[]).push(n)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(n,e=ue){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(n)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(n,e),!e.noAccessor){let t=Symbol(),i=this.getPropertyDescriptor(n,t,e);i!==void 0&&Ne(this.prototype,n,i)}}static getPropertyDescriptor(n,e,t){let{get:i,set:s}=Oe(this.prototype,n)??{get(){return this[e]},set(r){this[e]=r}};return{get:i,set(r){let o=i?.call(this);s?.call(this,r),this.requestUpdate(n,o,t)},configurable:!0,enumerable:!0}}static getPropertyOptions(n){return this.elementProperties.get(n)??ue}static _$Ei(){if(this.hasOwnProperty(C("elementProperties")))return;let n=Ue(this);n.finalize(),n.l!==void 0&&(this.l=[...n.l]),this.elementProperties=new Map(n.elementProperties)}static finalize(){if(this.hasOwnProperty(C("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(C("properties"))){let e=this.properties,t=[...je(e),...ze(e)];for(let i of t)this.createProperty(i,e[i])}let n=this[Symbol.metadata];if(n!==null){let e=litPropertyMetadata.get(n);if(e!==void 0)for(let[t,i]of e)this.elementProperties.set(t,i)}this._$Eh=new Map;for(let[e,t]of this.elementProperties){let i=this._$Eu(e,t);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(n){let e=[];if(Array.isArray(n)){let t=new Set(n.flat(1/0).reverse());for(let i of t)e.unshift(Z(i))}else n!==void 0&&e.push(Z(n));return e}static _$Eu(n,e){let t=e.attribute;return t===!1?void 0:typeof t=="string"?t:typeof n=="string"?n.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(n=>this.enableUpdating=n),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(n=>n(this))}addController(n){(this._$EO??=new Set).add(n),this.renderRoot!==void 0&&this.isConnected&&n.hostConnected?.()}removeController(n){this._$EO?.delete(n)}_$E_(){let n=new Map,e=this.constructor.elementProperties;for(let t of e.keys())this.hasOwnProperty(t)&&(n.set(t,this[t]),delete this[t]);n.size>0&&(this._$Ep=n)}createRenderRoot(){let n=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return he(n,this.constructor.elementStyles),n}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(n=>n.hostConnected?.())}enableUpdating(n){}disconnectedCallback(){this._$EO?.forEach(n=>n.hostDisconnected?.())}attributeChangedCallback(n,e,t){this._$AK(n,t)}_$ET(n,e){let t=this.constructor.elementProperties.get(n),i=this.constructor._$Eu(n,t);if(i!==void 0&&t.reflect===!0){let s=(t.converter?.toAttribute!==void 0?t.converter:R).toAttribute(e,t.type);this._$Em=n,s==null?this.removeAttribute(i):this.setAttribute(i,s),this._$Em=null}}_$AK(n,e){let t=this.constructor,i=t._$Eh.get(n);if(i!==void 0&&this._$Em!==i){let s=t.getPropertyOptions(i),r=typeof s.converter=="function"?{fromAttribute:s.converter}:s.converter?.fromAttribute!==void 0?s.converter:R;this._$Em=i;let o=r.fromAttribute(e,s.type);this[i]=o??this._$Ej?.get(i)??o,this._$Em=null}}requestUpdate(n,e,t,i=!1,s){if(n!==void 0){let r=this.constructor;if(i===!1&&(s=this[n]),t??=r.getPropertyOptions(n),!((t.hasChanged??q)(s,e)||t.useDefault&&t.reflect&&s===this._$Ej?.get(n)&&!this.hasAttribute(r._$Eu(n,t))))return;this.C(n,e,t)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(n,e,{useDefault:t,reflect:i,wrapped:s},r){t&&!(this._$Ej??=new Map).has(n)&&(this._$Ej.set(n,r??e??this[n]),s!==!0||r!==void 0)||(this._$AL.has(n)||(this.hasUpdated||t||(e=void 0),this._$AL.set(n,e)),i===!0&&this._$Em!==n&&(this._$Eq??=new Set).add(n))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let n=this.scheduleUpdate();return n!=null&&await n,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,s]of this._$Ep)this[i]=s;this._$Ep=void 0}let t=this.constructor.elementProperties;if(t.size>0)for(let[i,s]of t){let{wrapped:r}=s,o=this[i];r!==!0||this._$AL.has(i)||o===void 0||this.C(i,void 0,s,o)}}let n=!1,e=this._$AL;try{n=this.shouldUpdate(e),n?(this.willUpdate(e),this._$EO?.forEach(t=>t.hostUpdate?.()),this.update(e)):this._$EM()}catch(t){throw n=!1,this._$EM(),t}n&&this._$AE(e)}willUpdate(n){}_$AE(n){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(n)),this.updated(n)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(n){return!0}update(n){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(n){}firstUpdated(n){}};b.elementStyles=[],b.shadowRootOptions={mode:"open"},b[C("elementProperties")]=new Map,b[C("finalized")]=new Map,Be?.({ReactiveElement:b}),(B.reactiveElementVersions??=[]).push("2.1.2");var ie=globalThis,_e=a=>a,V=ie.trustedTypes,ge=V?V.createPolicy("lit-html",{createHTML:a=>a}):void 0,xe="$lit$",y=`lit$${Math.random().toFixed(9).slice(2)}$`,$e="?"+y,qe=`<${$e}>`,k=document,M=()=>k.createComment(""),H=a=>a===null||typeof a!="object"&&typeof a!="function",se=Array.isArray,Ve=a=>se(a)||typeof a?.[Symbol.iterator]=="function",Y=`[ 	
\f\r]`,P=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,fe=/-->/g,me=/>/g,$=RegExp(`>|${Y}(?:([^\\s"'>=/]+)(${Y}*=${Y}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),be=/'/g,ve=/"/g,we=/^(?:script|style|textarea|title)$/i,re=a=>(n,...e)=>({_$litType$:a,strings:n,values:e}),l=re(1),at=re(2),ot=re(3),A=Symbol.for("lit-noChange"),c=Symbol.for("lit-nothing"),ye=new WeakMap,w=k.createTreeWalker(k,129);function ke(a,n){if(!se(a)||!a.hasOwnProperty("raw"))throw Error("invalid template strings array");return ge!==void 0?ge.createHTML(n):n}var We=(a,n)=>{let e=a.length-1,t=[],i,s=n===2?"<svg>":n===3?"<math>":"",r=P;for(let o=0;o<e;o++){let d=a[o],h,u,p=-1,m=0;for(;m<d.length&&(r.lastIndex=m,u=r.exec(d),u!==null);)m=r.lastIndex,r===P?u[1]==="!--"?r=fe:u[1]!==void 0?r=me:u[2]!==void 0?(we.test(u[2])&&(i=RegExp("</"+u[2],"g")),r=$):u[3]!==void 0&&(r=$):r===$?u[0]===">"?(r=i??P,p=-1):u[1]===void 0?p=-2:(p=r.lastIndex-u[2].length,h=u[1],r=u[3]===void 0?$:u[3]==='"'?ve:be):r===ve||r===be?r=$:r===fe||r===me?r=P:(r=$,i=void 0);let v=r===$&&a[o+1].startsWith("/>")?" ":"";s+=r===P?d+qe:p>=0?(t.push(h),d.slice(0,p)+xe+d.slice(p)+y+v):d+y+(p===-2?o:v)}return[ke(a,s+(a[e]||"<?>")+(n===2?"</svg>":n===3?"</math>":"")),t]},N=class a{constructor({strings:n,_$litType$:e},t){let i;this.parts=[];let s=0,r=0,o=n.length-1,d=this.parts,[h,u]=We(n,e);if(this.el=a.createElement(h,t),w.currentNode=this.el.content,e===2||e===3){let p=this.el.content.firstChild;p.replaceWith(...p.childNodes)}for(;(i=w.nextNode())!==null&&d.length<o;){if(i.nodeType===1){if(i.hasAttributes())for(let p of i.getAttributeNames())if(p.endsWith(xe)){let m=u[r++],v=i.getAttribute(p).split(y),z=/([.?@])?(.*)/.exec(m);d.push({type:1,index:s,name:z[2],strings:v,ctor:z[1]==="."?Q:z[1]==="?"?ee:z[1]==="@"?te:E}),i.removeAttribute(p)}else p.startsWith(y)&&(d.push({type:6,index:s}),i.removeAttribute(p));if(we.test(i.tagName)){let p=i.textContent.split(y),m=p.length-1;if(m>0){i.textContent=V?V.emptyScript:"";for(let v=0;v<m;v++)i.append(p[v],M()),w.nextNode(),d.push({type:2,index:++s});i.append(p[m],M())}}}else if(i.nodeType===8)if(i.data===$e)d.push({type:2,index:s});else{let p=-1;for(;(p=i.data.indexOf(y,p+1))!==-1;)d.push({type:7,index:s}),p+=y.length-1}s++}}static createElement(n,e){let t=k.createElement("template");return t.innerHTML=n,t}};function S(a,n,e=a,t){if(n===A)return n;let i=t!==void 0?e._$Co?.[t]:e._$Cl,s=H(n)?void 0:n._$litDirective$;return i?.constructor!==s&&(i?._$AO?.(!1),s===void 0?i=void 0:(i=new s(a),i._$AT(a,e,t)),t!==void 0?(e._$Co??=[])[t]=i:e._$Cl=i),i!==void 0&&(n=S(a,i._$AS(a,n.values),i,t)),n}var X=class{constructor(n,e){this._$AV=[],this._$AN=void 0,this._$AD=n,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(n){let{el:{content:e},parts:t}=this._$AD,i=(n?.creationScope??k).importNode(e,!0);w.currentNode=i;let s=w.nextNode(),r=0,o=0,d=t[0];for(;d!==void 0;){if(r===d.index){let h;d.type===2?h=new O(s,s.nextSibling,this,n):d.type===1?h=new d.ctor(s,d.name,d.strings,this,n):d.type===6&&(h=new ne(s,this,n)),this._$AV.push(h),d=t[++o]}r!==d?.index&&(s=w.nextNode(),r++)}return w.currentNode=k,i}p(n){let e=0;for(let t of this._$AV)t!==void 0&&(t.strings!==void 0?(t._$AI(n,t,e),e+=t.strings.length-2):t._$AI(n[e])),e++}},O=class a{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(n,e,t,i){this.type=2,this._$AH=c,this._$AN=void 0,this._$AA=n,this._$AB=e,this._$AM=t,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let n=this._$AA.parentNode,e=this._$AM;return e!==void 0&&n?.nodeType===11&&(n=e.parentNode),n}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(n,e=this){n=S(this,n,e),H(n)?n===c||n==null||n===""?(this._$AH!==c&&this._$AR(),this._$AH=c):n!==this._$AH&&n!==A&&this._(n):n._$litType$!==void 0?this.$(n):n.nodeType!==void 0?this.T(n):Ve(n)?this.k(n):this._(n)}O(n){return this._$AA.parentNode.insertBefore(n,this._$AB)}T(n){this._$AH!==n&&(this._$AR(),this._$AH=this.O(n))}_(n){this._$AH!==c&&H(this._$AH)?this._$AA.nextSibling.data=n:this.T(k.createTextNode(n)),this._$AH=n}$(n){let{values:e,_$litType$:t}=n,i=typeof t=="number"?this._$AC(n):(t.el===void 0&&(t.el=N.createElement(ke(t.h,t.h[0]),this.options)),t);if(this._$AH?._$AD===i)this._$AH.p(e);else{let s=new X(i,this),r=s.u(this.options);s.p(e),this.T(r),this._$AH=s}}_$AC(n){let e=ye.get(n.strings);return e===void 0&&ye.set(n.strings,e=new N(n)),e}k(n){se(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,t,i=0;for(let s of n)i===e.length?e.push(t=new a(this.O(M()),this.O(M()),this,this.options)):t=e[i],t._$AI(s),i++;i<e.length&&(this._$AR(t&&t._$AB.nextSibling,i),e.length=i)}_$AR(n=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);n!==this._$AB;){let t=_e(n).nextSibling;_e(n).remove(),n=t}}setConnected(n){this._$AM===void 0&&(this._$Cv=n,this._$AP?.(n))}},E=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(n,e,t,i,s){this.type=1,this._$AH=c,this._$AN=void 0,this.element=n,this.name=e,this._$AM=i,this.options=s,t.length>2||t[0]!==""||t[1]!==""?(this._$AH=Array(t.length-1).fill(new String),this.strings=t):this._$AH=c}_$AI(n,e=this,t,i){let s=this.strings,r=!1;if(s===void 0)n=S(this,n,e,0),r=!H(n)||n!==this._$AH&&n!==A,r&&(this._$AH=n);else{let o=n,d,h;for(n=s[0],d=0;d<s.length-1;d++)h=S(this,o[t+d],e,d),h===A&&(h=this._$AH[d]),r||=!H(h)||h!==this._$AH[d],h===c?n=c:n!==c&&(n+=(h??"")+s[d+1]),this._$AH[d]=h}r&&!i&&this.j(n)}j(n){n===c?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,n??"")}},Q=class extends E{constructor(){super(...arguments),this.type=3}j(n){this.element[this.name]=n===c?void 0:n}},ee=class extends E{constructor(){super(...arguments),this.type=4}j(n){this.element.toggleAttribute(this.name,!!n&&n!==c)}},te=class extends E{constructor(n,e,t,i,s){super(n,e,t,i,s),this.type=5}_$AI(n,e=this){if((n=S(this,n,e,0)??c)===A)return;let t=this._$AH,i=n===c&&t!==c||n.capture!==t.capture||n.once!==t.once||n.passive!==t.passive,s=n!==c&&(t===c||i);i&&this.element.removeEventListener(this.name,this,t),s&&this.element.addEventListener(this.name,this,n),this._$AH=n}handleEvent(n){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,n):this._$AH.handleEvent(n)}},ne=class{constructor(n,e,t){this.element=n,this.type=6,this._$AN=void 0,this._$AM=e,this.options=t}get _$AU(){return this._$AM._$AU}_$AI(n){S(this,n)}};var Fe=ie.litHtmlPolyfillSupport;Fe?.(N,O),(ie.litHtmlVersions??=[]).push("3.3.3");var Ae=(a,n,e)=>{let t=e?.renderBefore??n,i=t._$litPart$;if(i===void 0){let s=e?.renderBefore??null;t._$litPart$=i=new O(n.insertBefore(M(),s),s,void 0,e??{})}return i._$AI(a),i};var ae=globalThis,x=class extends b{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let n=super.createRenderRoot();return this.renderOptions.renderBefore??=n.firstChild,n}update(n){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(n),this._$Do=Ae(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return A}};x._$litElement$=!0,x.finalized=!0,ae.litElementHydrateSupport?.({LitElement:x});var Ke=ae.litElementPolyfillSupport;Ke?.({LitElement:x});(ae.litElementVersions??=[]).push("4.2.2");var Se=a=>(n,e)=>{e!==void 0?e.addInitializer(()=>{customElements.define(a,n)}):customElements.define(a,n)};var Je={attribute:!0,type:String,converter:R,reflect:!1,hasChanged:q},Ge=(a=Je,n,e)=>{let{kind:t,metadata:i}=e,s=globalThis.litPropertyMetadata.get(i);if(s===void 0&&globalThis.litPropertyMetadata.set(i,s=new Map),t==="setter"&&((a=Object.create(a)).wrapped=!0),s.set(e.name,a),t==="accessor"){let{name:r}=e;return{set(o){let d=n.get.call(this);n.set.call(this,o),this.requestUpdate(r,d,a,!0,o)},init(o){return o!==void 0&&this.C(r,void 0,a,o),o}}}if(t==="setter"){let{name:r}=e;return function(o){let d=this[r];n.call(this,o),this.requestUpdate(r,d,a,!0,o)}}throw Error("Unsupported decorator location: "+t)};function j(a){return(n,e)=>typeof e=="object"?Ge(a,n,e):((t,i,s)=>{let r=i.hasOwnProperty(s);return i.constructor.createProperty(s,t),r?Object.getOwnPropertyDescriptor(i,s):void 0})(a,n,e)}function f(a){return j({...a,state:!0,attribute:!1})}var oe={title:"Rename Everywhere",step:"Step {n} of 3",step_rename:"Rename",step_preview:"Preview",step_done:"Done",form_heading:"Which entity should get a new ID?",entity:"Entity",entity_placeholder:"Search by name or ID",entity_more:"Showing {shown} of {total}. Keep typing to narrow it down.",entity_none:"No entity matches.",entity_change:"Choose another",new_id:"New ID",suggestions:"Suggestions from area and name",keeps_name:"The display name \u201C{name}\u201D stays as it is. History and statistics move along.",search:"Find every place",searching:"Searching\u2026",id_ok:"Valid and not taken yet",id_empty:"Enter the new ID.",id_invalid:"Only lower-case letters, digits and underscores, not at the start or end.",id_same:"This is the current ID.",id_taken:"Another entity already has this ID.",recent:"Recently renamed",recent_none:"Nothing renamed yet.",places_n:"{n} places",place_1:"1 place",undo:"Undo",undo_confirm:"Put everything back?",yes:"Yes",no:"No",undoing:"Putting back\u2026",status_undone:"undone",status_rolled_back:"not carried out",status_in_progress:"interrupted",undo_done:"Everything is back as it was.",undo_force:"Restore the backup anyway",undo_force_hint:"Edits made after the rename will be lost.",preview_heading:"This will change",preview_nothing:"Nothing uses this ID",nothing_text:"No file, no dashboard and no helper refers to this entity. You can still rename it: history and statistics move along.",pill_places:"places",pill_sources:"locations",pill_manual_1:"1 place to check by hand",pill_manual_n:"{n} places to check by hand",pill_uncertain:"uncertain, not ticked",dashboard:"Dashboard",dashboard_default:"Overview",helper:"Helper",person:"Person",energy_settings:"Energy settings",settings_1:"1 setting",settings_n:"{n} settings",notices_heading:"Other settings that use the ID",notices_text:"These belong to another integration, an area or a voice assistant. Rename Everywhere never changes them. Some follow a rename by themselves; the result says which still use the old ID.",area:"Area",assistant:"Voice assistant",interrupted_heading:"A rename was interrupted",interrupted_text:"Home Assistant stopped while it ran. Files, dashboards, helpers or the ID may be half changed. Putting it back restores the state before that run.",interrupted_undo:"Put everything back",tool_rule:"Rename several by a rule",tool_orphans:"Find references to missing entities",tool_single:"Rename a single entity",rule_heading:"Which entities should get a new ID?",rule_find:"Search for",rule_find_hint:"Text in the part after the dot, for example the model of a device.",rule_replace:"Replace with",rule_replace_hint:"Leave empty to remove the text.",rule_regex:"Regular expression",rule_none:"No entity matches.",rule_count_1:"1 entity gets a new ID",rule_count_n:"{n} entities get a new ID",rule_truncated:"Only the first {n} are taken along. Run the rule again afterwards for the rest.",rule_invalid:"Left out, because the result is not a valid ID: {list}",orphans_heading:"Which references point nowhere?",orphans_title:"References to missing entities",orphans_text:"These IDs are used but belong to no entity, for example after a device was removed. Give one to the entity that is meant, and every place is updated.",orphans_none:"Every entity ID in files, dashboards and helpers belongs to an entity.",orphans_assign:"Give to an entity",orphans_assign_heading:"Which entity is meant by {id}?",orphans_cancel:"Cancel",orphans_again:"Search again",line:"Line {n}",where_comment:"comment",where_key:"key",certain:"certain",likely:"likely",uncertain:"uncertain",show_more:"Show {n} more",show_less:"Show fewer",select_all:"All",select_none:"None",manual_heading:"Please check by hand",manual_text:"These places put an ID together while they run. They may mean this entity and cannot be changed automatically.",kept_1:"1 action call stays as it is. Home Assistant names a script\u2019s action after its key in the file, not after its entity ID, so the call keeps working.",kept_n:"{n} action calls stay as they are. Home Assistant names a script\u2019s action after its key in the file, not after its entity ID, so the calls keep working.",problems_heading:"This rename is not possible",problem_invalid_old_id:"{id} is not a valid entity ID.",problem_invalid_new_id:"{detail} is not a valid entity ID.",problem_same_id:"The new ID is the current one.",problem_domain_changed:"The part before the dot cannot change ({id} \u2192 {detail}).",problem_duplicate_target:"{detail} is used as a new ID twice.",problem_unknown_entity:"{id} does not exist.",problem_target_exists:"{detail} is already taken.",problem_not_in_registry:"{id} has no unique ID, so Home Assistant cannot rename it. Change it where it is defined.",skipped_files:"Not searched (too large or unreadable): {files}",dashboards_unreadable:"Dashboards could not be read and are not part of this preview.",footer_hint:"Everything is backed up first. Then Home Assistant checks the configuration.",back:"Back",apply_n:"Change {n} places",apply_1:"Change 1 place",apply_0:"Rename the entity",applying:"Changing\u2026",done_n:"{n} places changed",done_1:"1 place changed",done_0:"Entity renamed",ok_backup:"Backup created",ok_changed:"{what} changed",files_1:"1 file",files_n:"{n} files",dashboards_1:"1 dashboard",dashboards_n:"{n} dashboards",and:" and ",ok_config:"Configuration checked, no new errors",ok_renamed:"Entity renamed, history moved along",ok_reload:"Reloaded, no restart needed",bad_reload:"Reloading failed for {list}. Restart Home Assistant to be sure.",ok_verified_none:"Checked again: the old ID is gone",ok_verified_left:"Checked again: the old ID only remains where you left it",bad_verified:"Checked again: {n} places still use the old ID",left_heading_1:"1 place left for you",left_heading_n:"{n} places left for you",left_text:"Places you unticked, places that build the ID while they run, and settings of other integrations that still hold it.",undo_text:"Not right after all? Undo puts every place and the old ID back.",another:"Rename another",coffee_text:"Did it save you an evening?",coffee_link:"Buy me a coffee",error_heading:"That did not work",pending_heading_1:"1 place still uses an old ID",pending_heading_n:"{n} places still use an old ID",pending_text:"Renamed in Home Assistant itself. Files, dashboards or helpers still name the old ID.",pending_show:"Show the places",more_renames:"and {n} more",preview_heading_follow_up:"These places still use the old ID",footer_hint_follow_up:"The new ID is in place already. Everything is backed up first, then Home Assistant checks the configuration.",undo_text_follow_up:"Not right after all? Undo puts every place back. The new ID stays.",problem_old_id_in_use:"{id} is in use again. Places that name it point at an entity and are left alone.",problem_target_missing:"{detail} no longer exists."},Ze={title:"Rename Everywhere",step:"Schritt {n} von 3",step_rename:"Umbenennen",step_preview:"Vorschau",step_done:"Fertig",form_heading:"Welche Entit\xE4t soll eine neue ID bekommen?",entity:"Entit\xE4t",entity_placeholder:"Nach Name oder ID suchen",entity_more:"{shown} von {total} angezeigt. Weitertippen grenzt die Auswahl ein.",entity_none:"Keine passende Entit\xE4t.",entity_change:"Andere w\xE4hlen",new_id:"Neue ID",suggestions:"Vorschl\xE4ge aus Bereich und Name",keeps_name:"Der Anzeigename \u201E{name}\u201C bleibt, wie er ist. Verlauf und Statistik wandern mit.",search:"Fundstellen suchen",searching:"Suche l\xE4uft\u2026",id_ok:"G\xFCltig und noch nicht vergeben",id_empty:"Bitte die neue ID eingeben.",id_invalid:"Nur Kleinbuchstaben, Ziffern und Unterstriche, nicht am Anfang oder Ende.",id_same:"Das ist die bisherige ID.",id_taken:"Diese ID hat schon eine andere Entit\xE4t.",recent:"Zuletzt umbenannt",recent_none:"Noch nichts umbenannt.",places_n:"{n} Stellen",place_1:"1 Stelle",undo:"R\xFCckg\xE4ngig",undo_confirm:"Alles zur\xFCckstellen?",yes:"Ja",no:"Nein",undoing:"Wird zur\xFCckgestellt\u2026",status_undone:"zur\xFCckgestellt",status_rolled_back:"nicht ausgef\xFChrt",status_in_progress:"abgebrochen",undo_done:"Alles ist wieder wie vorher.",undo_force:"Sicherung trotzdem zur\xFCckspielen",undo_force_hint:"\xC4nderungen nach der Umbenennung gehen dabei verloren.",preview_heading:"Das wird ge\xE4ndert",preview_nothing:"Nichts verwendet diese ID",nothing_text:"Keine Datei und kein Dashboard verweist auf diese Entit\xE4t. Umbenennen geht trotzdem: Verlauf und Statistik wandern mit.",pill_places:"Fundstellen",pill_sources:"Orte",pill_manual_1:"1 Stelle von Hand pr\xFCfen",pill_manual_n:"{n} Stellen von Hand pr\xFCfen",pill_uncertain:"unsicher, nicht angehakt",dashboard:"Dashboard",dashboard_default:"\xDCbersicht",helper:"Helfer",person:"Person",energy_settings:"Energie-Einstellungen",settings_1:"1 Einstellung",settings_n:"{n} Einstellungen",notices_heading:"Weitere Einstellungen mit dieser ID",notices_text:"Sie geh\xF6ren einer anderen Integration, einem Bereich oder einem Sprachassistenten. Rename Everywhere \xE4ndert sie nie. Manche ziehen selbst nach; das Ergebnis zeigt, welche die alte ID noch verwenden.",area:"Bereich",assistant:"Sprachassistent",interrupted_heading:"Eine Umbenennung wurde unterbrochen",interrupted_text:"Home Assistant wurde w\xE4hrenddessen beendet. Dateien, Dashboards, Helfer oder die ID k\xF6nnen halb ge\xE4ndert sein. Zur\xFCckstellen bringt alles auf den Stand vor diesem Lauf.",interrupted_undo:"Alles zur\xFCckstellen",tool_rule:"Mehrere nach Muster umbenennen",tool_orphans:"Verwaiste Verweise suchen",tool_single:"Einzelne Entit\xE4t umbenennen",rule_heading:"Welche Entit\xE4ten sollen eine neue ID bekommen?",rule_find:"Suchen nach",rule_find_hint:"Text im Teil nach dem Punkt, zum Beispiel das Modell eines Ger\xE4ts.",rule_replace:"Ersetzen durch",rule_replace_hint:"Leer lassen, um den Text zu entfernen.",rule_regex:"Regul\xE4rer Ausdruck",rule_none:"Keine Entit\xE4t passt.",rule_count_1:"1 Entit\xE4t bekommt eine neue ID",rule_count_n:"{n} Entit\xE4ten bekommen eine neue ID",rule_truncated:"Nur die ersten {n} werden mitgenommen. Die Regel danach f\xFCr den Rest noch einmal anwenden.",rule_invalid:"Ausgelassen, weil das Ergebnis keine g\xFCltige ID ist: {list}",orphans_heading:"Welche Verweise zeigen ins Leere?",orphans_title:"Verweise auf fehlende Entit\xE4ten",orphans_text:"Diese IDs werden verwendet, geh\xF6ren aber zu keiner Entit\xE4t, etwa nach einem entfernten Ger\xE4t. Weise eine der gemeinten Entit\xE4t zu, dann wird jede Stelle angepasst.",orphans_none:"Jede Entit\xE4ts-ID in Dateien, Dashboards und Helfern geh\xF6rt zu einer Entit\xE4t.",orphans_assign:"Einer Entit\xE4t zuweisen",orphans_assign_heading:"Welche Entit\xE4t ist mit {id} gemeint?",orphans_cancel:"Abbrechen",orphans_again:"Neu suchen",line:"Zeile {n}",where_comment:"Kommentar",where_key:"Schl\xFCssel",certain:"sicher",likely:"wahrscheinlich",uncertain:"unsicher",show_more:"{n} weitere zeigen",show_less:"Weniger zeigen",select_all:"Alle",select_none:"Keine",manual_heading:"Bitte von Hand pr\xFCfen",manual_text:"Diese Stellen setzen eine ID erst beim Ausf\xFChren zusammen. Sie k\xF6nnen diese Entit\xE4t meinen und lassen sich nicht automatisch \xE4ndern.",kept_1:"1 Aktionsaufruf bleibt, wie er ist. Home Assistant benennt die Aktion eines Skripts nach seinem Schl\xFCssel in der Datei, nicht nach der Entit\xE4ts-ID. Der Aufruf funktioniert deshalb weiter.",kept_n:"{n} Aktionsaufrufe bleiben, wie sie sind. Home Assistant benennt die Aktion eines Skripts nach seinem Schl\xFCssel in der Datei, nicht nach der Entit\xE4ts-ID. Die Aufrufe funktionieren deshalb weiter.",problems_heading:"Diese Umbenennung ist nicht m\xF6glich",problem_invalid_old_id:"{id} ist keine g\xFCltige Entit\xE4ts-ID.",problem_invalid_new_id:"{detail} ist keine g\xFCltige Entit\xE4ts-ID.",problem_same_id:"Die neue ID ist die bisherige.",problem_domain_changed:"Der Teil vor dem Punkt kann sich nicht \xE4ndern ({id} \u2192 {detail}).",problem_duplicate_target:"{detail} wird zweimal als neue ID verwendet.",problem_unknown_entity:"{id} gibt es nicht.",problem_target_exists:"{detail} ist schon vergeben.",problem_not_in_registry:"{id} hat keine eindeutige ID, deshalb kann Home Assistant sie nicht umbenennen. Bitte dort \xE4ndern, wo sie definiert ist.",skipped_files:"Nicht durchsucht (zu gro\xDF oder nicht lesbar): {files}",dashboards_unreadable:"Die Dashboards lie\xDFen sich nicht lesen und sind nicht Teil dieser Vorschau.",footer_hint:"Vor dem \xC4ndern wird alles gesichert. Danach pr\xFCft Home Assistant die Konfiguration.",back:"Zur\xFCck",apply_n:"{n} Stellen \xE4ndern",apply_1:"1 Stelle \xE4ndern",apply_0:"Entit\xE4t umbenennen",applying:"Wird ge\xE4ndert\u2026",done_n:"{n} Stellen ge\xE4ndert",done_1:"1 Stelle ge\xE4ndert",done_0:"Entit\xE4t umbenannt",ok_backup:"Sicherung angelegt",ok_changed:"{what} ge\xE4ndert",files_1:"1 Datei",files_n:"{n} Dateien",dashboards_1:"1 Dashboard",dashboards_n:"{n} Dashboards",and:" und ",ok_config:"Konfiguration gepr\xFCft, keine neuen Fehler",ok_renamed:"Entit\xE4t umbenannt, Verlauf \xFCbernommen",ok_reload:"Neu geladen, kein Neustart n\xF6tig",bad_reload:"Neu laden ist f\xFCr {list} gescheitert. Bitte Home Assistant neu starten, um sicherzugehen.",ok_verified_none:"Nachgepr\xFCft: die alte ID kommt nicht mehr vor",ok_verified_left:"Nachgepr\xFCft: die alte ID steht nur noch dort, wo du sie gelassen hast",bad_verified:"Nachgepr\xFCft: {n} Stellen verwenden noch die alte ID",left_heading_1:"Noch 1 Stelle von Hand",left_heading_n:"Noch {n} Stellen von Hand",left_text:"Stellen, die du abgew\xE4hlt hast, Stellen, die die ID erst beim Ausf\xFChren bilden, und Einstellungen anderer Integrationen, die sie noch f\xFChren.",undo_text:"Doch nicht richtig? R\xFCckg\xE4ngig stellt jede Stelle und die alte ID wieder her.",another:"Weitere umbenennen",coffee_text:"Hat es dir einen Abend erspart?",coffee_link:"Einen Kaffee spendieren",error_heading:"Das hat nicht geklappt",pending_heading_1:"1 Stelle verwendet noch eine alte ID",pending_heading_n:"{n} Stellen verwenden noch eine alte ID",pending_text:"In Home Assistant selbst umbenannt. Dateien, Dashboards oder Helfer nennen noch die alte ID.",pending_show:"Stellen ansehen",more_renames:"und {n} weitere",preview_heading_follow_up:"Diese Stellen verwenden noch die alte ID",footer_hint_follow_up:"Die neue ID gilt bereits. Vor dem \xC4ndern wird alles gesichert, danach pr\xFCft Home Assistant die Konfiguration.",undo_text_follow_up:"Doch nicht richtig? R\xFCckg\xE4ngig stellt jede Stelle wieder her. Die neue ID bleibt.",problem_old_id_in_use:"{id} ist wieder vergeben. Stellen, die sie nennen, zeigen auf eine Entit\xE4t und bleiben, wie sie sind.",problem_target_missing:"{detail} gibt es nicht mehr."},Ye={en:oe,de:Ze};function F(a){return typeof a=="string"&&a?a:"en"}function Ee(a){let n=Ye[F(a).split("-")[0]]??oe;return(e,t={})=>(n[e]??oe[e]).replace(/\{(\w+)\}/g,(i,s)=>String(t[s]??""))}var De='<g fill="#10B981"><rect x="94" y="42" width="128" height="78" rx="39"/><circle cx="126" cy="154" r="17"/></g><circle cx="166" cy="190" r="15" fill="#3CC89B"/><circle cx="202" cy="221" r="13" fill="#7ADBBC"/><g fill="none" stroke="currentColor" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"><path d="M64 48v160"/><path d="M40 32h8a16 16 0 0 1 16 16a16 16 0 0 1 16-16h8"/><path d="M40 224h8a16 16 0 0 0 16-16a16 16 0 0 0 16 16h8"/></g>';var Ie=G`
  :host {
    --re-bg: var(--primary-background-color, #f3f5f8);
    --re-card: var(--card-background-color, #ffffff);
    --re-line: var(--divider-color, #dce1e7);
    --re-text: var(--primary-text-color, #1b1f24);
    --re-muted: var(--secondary-text-color, #4a5560);
    --re-accent: var(--primary-color, #0b5cad);
    --re-on-accent: var(--text-primary-color, #ffffff);
    --re-good: var(--success-color, #1e7a46);
    --re-bad: var(--error-color, #b3261e);
    --re-warn: var(--warning-color, #b7791f);
    --re-good-bg: color-mix(in srgb, var(--re-good) 15%, var(--re-card));
    --re-good-text: color-mix(in srgb, var(--re-good) 62%, var(--re-text));
    --re-bad-bg: color-mix(in srgb, var(--re-bad) 13%, var(--re-card));
    --re-bad-text: color-mix(in srgb, var(--re-bad) 68%, var(--re-text));
    --re-warn-bg: color-mix(in srgb, var(--re-warn) 18%, var(--re-card));
    --re-warn-line: color-mix(in srgb, var(--re-warn) 55%, var(--re-card));
    --re-warn-text: color-mix(in srgb, var(--re-warn) 45%, var(--re-text));
    --re-accent-bg: color-mix(in srgb, var(--re-accent) 13%, var(--re-card));
    --re-accent-text: color-mix(in srgb, var(--re-accent) 70%, var(--re-text));
    --re-mono: var(--ha-font-family-code, "Roboto Mono", ui-monospace, "SFMono-Regular", Menlo, monospace);

    display: flex;
    flex-direction: column;
    min-height: 100vh;
    background: var(--re-bg);
    color: var(--re-text);
    font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif);
    font-size: 15px;
    line-height: 1.45;
    -webkit-font-smoothing: antialiased;
  }
  * {
    box-sizing: border-box;
  }

  .bar {
    position: sticky;
    top: 0;
    z-index: 3;
    display: flex;
    align-items: center;
    gap: 4px;
    height: var(--header-height, 56px);
    padding: 0 12px;
    background: var(--app-header-background-color, var(--re-accent));
    color: var(--app-header-text-color, var(--re-on-accent));
    border-bottom: 1px solid var(--app-header-border-bottom, transparent);
  }
  .bar .mark {
    flex: 0 0 auto;
    margin-left: 6px;
  }
  .bar .name {
    font-size: 20px;
    padding-left: 8px;
  }

  main {
    flex: 1;
    width: 100%;
    max-width: 1080px;
    margin: 0 auto;
    padding: 28px 24px 0;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }
  main.padded {
    padding-bottom: 40px;
  }
  /* Announced regions must exist while empty; they take no room of their own. */
  .live {
    display: contents;
  }
  .head {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .step {
    color: var(--re-muted);
    font-size: 13px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }
  h1 {
    margin: 0;
    font-size: 26px;
    font-weight: 700;
    line-height: 1.2;
    text-wrap: balance;
  }
  .mono {
    font-family: var(--re-mono);
    font-size: 13.5px;
    overflow-wrap: anywhere;
  }
  .muted {
    color: var(--re-muted);
  }
  .columns {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    align-items: flex-start;
  }
  .card {
    background: var(--re-card);
    border: 1px solid var(--re-line);
    border-radius: 12px;
    min-width: 0;
  }
  .card.form {
    flex: 2 1 420px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .card.side {
    flex: 1 1 260px;
    overflow: hidden;
  }
  .card-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 12px 16px;
    font-weight: 500;
  }
  .card-title .count {
    color: var(--re-muted);
    font-weight: 400;
    white-space: nowrap;
  }
  .row {
    padding: 12px 16px;
    border-top: 1px solid var(--re-line);
  }

  /* Form */
  .field {
    display: flex;
    flex-direction: column;
    gap: 6px;
    position: relative;
  }
  label.name {
    font-weight: 500;
  }
  input[type="text"] {
    min-height: 44px;
    width: 100%;
    padding: 0 12px;
    border-radius: 8px;
    border: 1px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    background: var(--re-card);
    color: var(--re-text);
    font: inherit;
  }
  input[type="text"]:focus-visible,
  button:focus-visible,
  a:focus-visible {
    outline: 2px solid var(--re-accent);
    outline-offset: 2px;
  }
  .options {
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    z-index: 2;
    margin: 4px 0 0;
    padding: 4px;
    list-style: none;
    background: var(--re-card);
    border: 1px solid var(--re-line);
    border-radius: 10px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
    max-height: min(420px, 55vh);
    overflow: auto;
  }
  .options button {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 2px;
    width: 100%;
    min-height: 44px;
    padding: 8px 10px;
    border: 0;
    border-radius: 6px;
    background: none;
    color: inherit;
    font: inherit;
    text-align: left;
    cursor: pointer;
  }
  .options button:hover {
    background: color-mix(in srgb, var(--re-accent) 6%, var(--re-card));
  }
  /* The entry Enter would pick. Stronger than a hover, so the two are not confused. */
  .options button.active {
    background: var(--re-accent-bg);
    box-shadow: inset 3px 0 0 var(--re-accent);
  }
  .options .top {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
    width: 100%;
  }
  .options .top .muted {
    flex: 0 0 auto;
    font-size: 13px;
  }
  .options .more-options {
    position: sticky;
    bottom: -4px;
    margin: 4px -4px -4px;
    padding: 10px 14px;
    background: var(--re-card);
    border-top: 1px solid var(--re-line);
    color: var(--re-muted);
    font-size: 13px;
  }
  .options .empty {
    padding: 12px 10px;
    color: var(--re-muted);
  }
  .picked {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 16px;
    align-items: center;
    justify-content: space-between;
    padding: 10px 12px;
    border-radius: 8px;
    background: var(--re-bg);
    border: 1px solid var(--re-line);
  }
  .picked > div {
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }
  .idbox {
    display: flex;
    align-items: stretch;
    border: 2px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    border-radius: 8px;
    overflow: hidden;
    font-family: var(--re-mono);
  }
  .idbox.ok {
    border-color: var(--re-good);
  }
  .idbox.bad {
    border-color: var(--re-bad);
  }
  .idbox .prefix {
    display: flex;
    align-items: center;
    padding: 0 12px;
    background: var(--re-bg);
    color: var(--re-muted);
    white-space: nowrap;
  }
  .idbox input {
    flex: 1;
    min-width: 0;
    border: 0;
    border-radius: 0;
    font-family: inherit;
  }
  .idbox input:focus-visible {
    outline: none;
  }
  .idbox:focus-within {
    box-shadow: 0 0 0 2px color-mix(in srgb, var(--re-accent) 35%, transparent);
  }
  .hint {
    display: flex;
    align-items: center;
    gap: 6px;
    min-height: 22px;
  }
  .hint.ok {
    color: var(--re-good-text);
  }
  .hint.bad {
    color: var(--re-bad-text);
  }
  .chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .chip {
    min-height: 44px;
    padding: 0 14px;
    border-radius: 999px;
    border: 1px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    background: var(--re-card);
    color: var(--re-text);
    font-family: var(--re-mono);
    font-size: 14px;
    cursor: pointer;
  }
  .chip.on {
    border-color: var(--re-accent);
    background: var(--re-accent-bg);
    color: var(--re-accent-text);
  }
  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    justify-content: flex-end;
  }

  /* Buttons */
  .btn {
    min-height: 44px;
    padding: 0 18px;
    border-radius: 8px;
    border: 1px solid color-mix(in srgb, var(--re-muted) 55%, var(--re-card));
    background: var(--re-card);
    color: var(--re-text);
    font: inherit;
    cursor: pointer;
  }
  .btn.primary {
    padding: 0 20px;
    border-color: transparent;
    background: var(--re-accent);
    color: var(--re-on-accent);
    font-weight: 500;
  }
  .btn:disabled {
    opacity: 0.5;
    cursor: default;
  }
  .link {
    padding: 0;
    border: 0;
    background: none;
    color: var(--re-accent);
    font: inherit;
    text-decoration: underline;
    cursor: pointer;
  }
  a {
    color: var(--re-accent);
  }

  /* Preview */
  .rename {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    font-family: var(--re-mono);
    font-size: 14px;
  }
  .tag {
    padding: 4px 10px;
    border-radius: 6px;
    overflow-wrap: anywhere;
  }
  .tag.old,
  .del {
    background: var(--re-bad-bg);
    color: var(--re-bad-text);
  }
  .tag.new,
  .ins {
    background: var(--re-good-bg);
    color: var(--re-good-text);
  }
  .del {
    text-decoration: line-through;
    border-radius: 3px;
    padding: 0 2px;
  }
  .ins {
    border-radius: 3px;
    padding: 0 2px;
    margin-left: 2px;
  }
  .off .del {
    text-decoration: none;
    background: none;
    color: inherit;
    padding: 0;
  }
  .off .ins {
    display: none;
  }
  .pills {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
  }
  .pill {
    padding: 6px 12px;
    border-radius: 999px;
    background: var(--re-card);
    border: 1px solid var(--re-line);
  }
  .pill.warn {
    background: var(--re-warn-bg);
    border-color: var(--re-warn-line);
    color: var(--re-warn-text);
  }
  .group {
    overflow: hidden;
  }
  .finding {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    padding: 12px 16px;
    border-top: 1px solid var(--re-line);
    cursor: pointer;
  }
  .finding input {
    flex: 0 0 auto;
    width: 20px;
    height: 20px;
    margin: 2px 0 0;
    accent-color: var(--re-accent);
  }
  .finding .body {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .badge {
    flex: 0 0 auto;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 13px;
    white-space: nowrap;
  }
  .badge.certain {
    background: var(--re-good-bg);
    color: var(--re-good-text);
  }
  .badge.likely {
    background: var(--re-accent-bg);
    color: var(--re-accent-text);
  }
  .badge.uncertain {
    background: var(--re-warn-bg);
    color: var(--re-warn-text);
  }
  .more {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 20px;
    padding: 10px 16px;
    border-top: 1px solid var(--re-line);
  }
  .note {
    display: flex;
    gap: 12px;
    padding: 14px 16px;
    border-radius: 12px;
    background: var(--re-warn-bg);
    border: 1px solid var(--re-warn-line);
    color: var(--re-warn-text);
  }
  .note.error {
    background: var(--re-bad-bg);
    border-color: color-mix(in srgb, var(--re-bad) 50%, var(--re-card));
    color: var(--re-bad-text);
  }
  .note.info {
    background: var(--re-accent-bg);
    border-color: color-mix(in srgb, var(--re-accent) 40%, var(--re-card));
    color: var(--re-accent-text);
  }
  .note.good {
    background: var(--re-good-bg);
    border-color: color-mix(in srgb, var(--re-good) 45%, var(--re-card));
    color: var(--re-good-text);
  }
  .note svg {
    flex: 0 0 auto;
  }
  .note .body {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .note ul {
    margin: 0;
    padding-left: 18px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .footer {
    position: sticky;
    bottom: 0;
    margin: auto -24px 0;
    padding: 14px 24px;
    background: var(--re-card);
    border-top: 1px solid var(--re-line);
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    align-items: center;
    justify-content: space-between;
  }
  .footer .actions {
    flex: 1 0 auto;
  }

  /* Result */
  .checks {
    flex: 1 1 320px;
    margin: 0;
    padding: 8px 0;
    list-style: none;
  }
  .checks li {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 10px 16px;
  }
  .checks svg {
    flex: 0 0 auto;
    margin-top: 2px;
  }
  .main-column {
    flex: 2 1 420px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .main-column > .card.form {
    flex: 0 0 auto;
  }
  .tools {
    display: flex;
    flex-wrap: wrap;
    gap: 6px 20px;
    padding: 0 4px;
  }
  .check {
    display: flex;
    align-items: center;
    gap: 8px;
    min-height: 44px;
    cursor: pointer;
  }
  .check input {
    width: 18px;
    height: 18px;
    accent-color: var(--re-accent);
  }
  .pairs {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
    max-height: 264px;
    overflow-y: auto;
  }
  .pairs li {
    overflow-wrap: anywhere;
  }
  .orphan {
    padding: 12px 16px;
    border-top: 1px solid var(--re-line);
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .orphan .top {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: baseline;
    gap: 4px 12px;
  }
  .orphan .mono {
    overflow-wrap: anywhere;
  }
  .stack {
    flex: 1 1 320px;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .panel-body {
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .panel-body .actions {
    justify-content: flex-start;
  }

  @media (max-width: 600px) {
    main {
      padding: 20px 16px 0;
    }
    .footer {
      margin: auto -16px 0;
      padding: 10px 16px;
    }
    /* The screen is short: the buttons matter more than the reassurance. */
    .footer > .muted {
      display: none;
    }
    .footer .btn {
      flex: 1 1 auto;
    }
    h1 {
      font-size: 22px;
    }
    .finding {
      flex-wrap: wrap;
    }
    .finding .badge {
      margin-left: 32px;
    }
  }
`;var Xe="rename_everywhere",Te=5,D=5,K=60,Ce=/^(?!_)[a-z0-9_]+(?<!_)$/;function le(a){return a.toLowerCase().replace(/ß/g,"ss").normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g,"_").replace(/^_+|_+$/g,"")}var Qe="https://buymeacoffee.com/blizzard7987",et=l`<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"></path><path d="M13 6l6 6-6 6"></path></svg>`,Re=l`<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--re-good)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5 9-10"></path></svg>`,I=l`<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l9 16H3z"></path><path d="M12 10v4"></path><path d="M12 17h.01"></path></svg>`,_=class extends x{constructor(){super(...arguments);this.narrow=!1;this._view="form";this._busy="";this._error="";this._notice="";this._query="";this._open=!1;this._active=0;this._entityId="";this._objectId="";this._checked={};this._expanded=new Set;this._jobs=[];this._pending=[];this._confirmUndo="";this._conflictJob="";this._mode="single";this._find="";this._replace="";this._regex=!1;this._ruleError="";this._orphan="";this._suggestCount=0;this._loaded=!1}get _language(){return F(this.hass?.locale?.language??this.hass?.language)}get _t(){return Ee(this._language)}shouldUpdate(e){if(e.size===1&&e.has("hass")){let t=e.get("hass");return!t||F(t.locale?.language??t.language)!==this._language}return!0}updated(e){!this._loaded&&this.hass&&(this._loaded=!0,this._loadHistory(),this._loadPending()),e.has("_active")&&this.renderRoot.querySelector(".options button.active")?.scrollIntoView({block:"nearest"})}async _action(e,t={}){return(await this.hass.callWS({type:"call_service",domain:Xe,service:e,service_data:t,return_response:!0})).response}_fail(e){let t=e;this._error=t?.message??String(e)}async _loadHistory(){try{this._jobs=(await this._action("history")).jobs}catch{this._jobs=[]}}async _loadPending(){try{this._pending=(await this._action("pending")).batches}catch{this._pending=[]}}_name(e){return this.hass.states[e]?.attributes.friendly_name??this.hass.entities[e]?.name??e}_place(e){let t=this.hass.entities[e],i=t?.device_id?this.hass.devices[t.device_id]:void 0,s=t?.area_id??i?.area_id;return{area:s&&this.hass.areas[s]?.name||"",device:i?.name_by_user??i?.name??""}}_options(){let e=this._query.trim().toLowerCase().split(/\s+/).filter(Boolean),t=[],i=this._orphan?`${this._orphan.split(".")[0]}.`:"";for(let o of Object.keys(this.hass.entities)){if(i&&!o.startsWith(i))continue;let d=this._name(o),h=this._place(o).area,u=`${d} ${o} ${h}`.toLowerCase();e.every(p=>u.includes(p))&&t.push({id:o,name:d,area:h})}let s=e[0]??"",r=o=>s&&(o.name.toLowerCase().startsWith(s)||o.id.includes(`.${s}`))?0:1;return t.sort((o,d)=>r(o)-r(d)||o.name.localeCompare(d.name)||o.id.localeCompare(d.id)),{shown:t.slice(0,K),total:t.length}}get _domain(){return this._entityId.split(".")[0]??""}get _newId(){return`${this._domain}.${this._objectId}`}_taken(e){return e in this.hass.states||e in this.hass.entities}_check(){let e=this._t;return this._objectId?Ce.test(this._objectId)?this._newId===this._entityId?{ok:!1,text:e("id_same")}:this._taken(this._newId)?{ok:!1,text:e("id_taken")}:{ok:!0,text:e("id_ok")}:{ok:!1,text:e("id_invalid")}:{ok:!1,text:e("id_empty")}}_suggestions(){let{area:e,device:t}=this._place(this._entityId),i=le(this._name(this._entityId)),s=le(e),r=[s&&!i.startsWith(s)?`${s}_${i}`:i,i,s&&t?`${s}_${le(t)}`:""],o=this._entityId.split(".")[1];return[...new Set(r)].filter(d=>d&&d!==o&&Ce.test(d)&&!this._taken(`${this._domain}.${d}`)).slice(0,3)}_pick(e){if(this._orphan){this._assign(e.id);return}this._entityId=e.id,this._objectId=e.id.split(".")[1]??"",this._query="",this._open=!1,this._error="",this._notice="",this.updateComplete.then(()=>{let t=this.renderRoot.querySelector("#new-id");t?.focus(),t?.select()})}_unpick(){this._entityId="",this._objectId="",this.updateComplete.then(()=>this.renderRoot.querySelector("#entity")?.focus())}_queryKey(e,t){e.key==="ArrowDown"?(e.preventDefault(),this._open=!0,this._active=Math.min(this._active+1,t.length-1)):e.key==="ArrowUp"?(e.preventDefault(),this._active=Math.max(this._active-1,0)):e.key==="Enter"&&this._open&&t[this._active]?(e.preventDefault(),this._pick(t[this._active])):e.key==="Escape"&&(this._open=!1)}async _search(e){e?.preventDefault(),!(this._busy||!this._check().ok)&&await this._showPreview("search",{entity_id:this._entityId,new_entity_id:this._newId})}async _followUp(){if(this._busy||!this._pending.length)return;let e={};for(let t of this._pending)Object.assign(e,t.renames);await this._showPreview("follow",{renames:e,already_renamed:!0})}_setMode(e){this._mode=e,this._error="",this._notice="",this._orphan="",this._entityId="",this._objectId="",this._query="",e==="orphans"&&this._loadOrphans()}_ruleChanged(){window.clearTimeout(this._suggestTimer),this._suggestTimer=window.setTimeout(()=>void this._suggest(),300)}async _suggest(){let e=++this._suggestCount;if(!this._find){this._suggestion=void 0,this._ruleError="";return}try{let t=await this._action("suggest",{find:this._find,replace:this._replace,regex:this._regex});if(e!==this._suggestCount)return;this._suggestion=t,this._ruleError=""}catch(t){if(e!==this._suggestCount)return;this._suggestion=void 0,this._ruleError=t?.message??String(t)}}async _searchRule(e){e?.preventDefault();let t=this._suggestion?.renames??{};this._busy||!Object.keys(t).length||await this._showPreview("search",{renames:t})}async _loadOrphans(){if(!this._busy){this._busy="orphans",this._error="";try{this._orphans=await this._action("orphans")}catch(e){this._fail(e)}finally{this._busy=""}}}async _assign(e){let t=this._orphan;this._open=!1,this._query="",await this._showPreview("follow",{renames:{[t]:e},already_renamed:!0})}async _showPreview(e,t){this._busy=e,this._error="",this._notice="";try{let i=await this._action("preview",t),s={};for(let r of i.sources)s[r.name]=new Set(r.findings.filter(o=>o.confidence!=="uncertain").map(o=>o.index));this._preview=i,this._checked=s,this._expanded=new Set,this._view="preview",window.scrollTo({top:0})}catch(i){this._fail(i)}finally{this._busy=""}}_toggle(e,t,i){let s=new Set(this._checked[e.name]);i?s.add(t.index):s.delete(t.index),this._checked={...this._checked,[e.name]:s}}_toggleAll(e,t){this._checked={...this._checked,[e.name]:new Set(t?e.findings.map(i=>i.index):[])}}_expand(e){let t=new Set(this._expanded);t.has(e.name)?t.delete(e.name):t.add(e.name),this._expanded=t}get _selected(){return Object.values(this._checked).reduce((e,t)=>e+t.size,0)}async _apply(){let e=this._preview;if(this._busy||!e?.ok)return;this._busy="apply",this._error="";let t={},i=!1;for(let s of e.sources){let r=this._checked[s.name]??new Set,o=s.findings.filter(d=>!r.has(d.index)).map(d=>d.index);o.length&&(t[s.name]=o),s.findings.some(d=>d.confidence==="uncertain"&&r.has(d.index))&&(i=!0)}try{this._result=await this._action("apply",{plan_id:e.plan_id,include_uncertain:i,skip:t}),this._view="result",window.scrollTo({top:0}),this._loadHistory(),this._loadPending()}catch(s){this._fail(s)}finally{this._busy=""}}async _undo(e,t=!1){if(!this._busy){this._busy="undo",this._error="",this._notice="",this._confirmUndo="";try{let i=await this._action("undo",{job_id:e,force:t});this._conflictJob="",this._notice=this._t("undo_done"),i.restart_recommended&&(this._error=this._t("bad_reload",{list:i.reload_failed.join(", ")})),this._restart()}catch(i){this._fail(i),this._conflictJob=i?.translation_key==="undo_conflict"?e:""}finally{this._busy="",this._loadHistory(),this._loadPending()}}}_restart(){this._view="form",this._preview=void 0,this._result=void 0,this._entityId="",this._objectId="",this._query="",this._mode="single",this._orphan="",this._orphans=void 0,this._find="",this._replace="",this._suggestion=void 0,this._ruleError=""}_another(){this._error="",this._notice="",this._restart()}render(){if(!this.hass)return l``;let e=this._t;return l`
      <header class="bar">
        <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
        <svg
          class="mark"
          aria-hidden="true"
          width="26"
          height="26"
          viewBox="0 0 256 256"
          .innerHTML=${De}
        ></svg>
        <div class="name">${e("title")}</div>
      </header>
      <main class=${this._view==="preview"?"":"padded"}>
        ${this._view==="form"?this._renderForm():this._view==="preview"?this._renderPreview():this._renderResult()}
      </main>
    `}_renderMessages(){let e=this._t;return l`
      <div class="live" aria-live="polite">
        ${this._notice?l`<div class="note good" role="status">
              <div class="body"><span>${this._notice}</span></div>
            </div>`:c}
      </div>
      <div class="live" aria-live="assertive">
        ${this._error?l`<div class="note error" role="alert">
              ${I}
              <div class="body">
                <strong>${e("error_heading")}</strong>
                <span>${this._error}</span>
                ${this._conflictJob?l`<span>${e("undo_force_hint")}</span>
                      <div class="actions" style="justify-content:flex-start">
                        <button
                          type="button"
                          class="btn"
                          ?disabled=${!!this._busy}
                          @click=${()=>this._undo(this._conflictJob,!0)}
                        >
                          ${e("undo_force")}
                        </button>
                      </div>`:c}
              </div>
            </div>`:c}
      </div>
    `}_renderForm(){let e=this._t,t=this._mode==="rule"?e("rule_heading"):this._mode==="orphans"?this._orphan?e("orphans_assign_heading",{id:this._orphan}):e("orphans_heading"):e("form_heading");return l`
      <div class="head">
        <div class="step">${e("step",{n:1})} · ${e("step_rename")}</div>
        <h1>${t}</h1>
      </div>
      ${this._renderMessages()} ${this._renderInterrupted()} ${this._renderPending()}
      <div class="columns">
        <div class="main-column">
          ${this._mode==="rule"?l`<form class="card form" @submit=${this._searchRule}>${this._renderRule()}</form>`:this._mode==="orphans"?this._orphan?l`<div class="card form">
                    ${this._renderPicker()}
                    <div class="actions">
                      <button type="button" class="btn" @click=${()=>this._orphan=""}>
                        ${e("orphans_cancel")}
                      </button>
                    </div>
                  </div>`:this._renderOrphans():l`<form class="card form" @submit=${this._search}>
                  ${this._entityId?this._renderPicked():this._renderPicker()}
                </form>`}
          <div class="tools">
            ${this._mode!=="single"?l`<button type="button" class="link" @click=${()=>this._setMode("single")}>
                  ${e("tool_single")}
                </button>`:c}
            ${this._mode!=="rule"?l`<button type="button" class="link" @click=${()=>this._setMode("rule")}>
                  ${e("tool_rule")}
                </button>`:c}
            ${this._mode!=="orphans"?l`<button type="button" class="link" @click=${()=>this._setMode("orphans")}>
                  ${e("tool_orphans")}
                </button>`:c}
          </div>
        </div>
        ${this._renderRecent()}
      </div>
    `}_renderInterrupted(){let e=this._t,t=this._jobs.filter(i=>i.status==="in_progress");return t.length?l`${t.map(i=>l`<div class="note error" role="alert">
          ${I}
          <div class="body">
            <strong>${e("interrupted_heading")}</strong>
            <span>${e("interrupted_text")}</span>
            <ul class="mono">
              ${Object.entries(i.renames).slice(0,D).map(([s,r])=>l`<li>${s} → ${r}</li>`)}
            </ul>
            <span class="muted">${this._when(i)}</span>
            <div class="actions" style="justify-content:flex-start">
              <button
                type="button"
                class="btn primary"
                ?disabled=${!!this._busy}
                @click=${()=>this._undo(i.job_id)}
              >
                ${this._busy==="undo"?e("undoing"):e("interrupted_undo")}
              </button>
            </div>
          </div>
        </div>`)}`:c}_renderRule(){let e=this._t,t=this._suggestion,i=Object.entries(t?.renames??{});return l`
      <div class="field">
        <label class="name" for="rule-find">${e("rule_find")}</label>
        <input
          id="rule-find"
          type="text"
          autocomplete="off"
          autocapitalize="none"
          spellcheck="false"
          aria-describedby="rule-find-hint"
          .value=${this._find}
          @input=${s=>{this._find=s.target.value,this._ruleChanged()}}
        />
        <span id="rule-find-hint" class="muted">${e("rule_find_hint")}</span>
      </div>
      <div class="field">
        <label class="name" for="rule-replace">${e("rule_replace")}</label>
        <input
          id="rule-replace"
          type="text"
          autocomplete="off"
          autocapitalize="none"
          spellcheck="false"
          aria-describedby="rule-replace-hint"
          .value=${this._replace}
          @input=${s=>{this._replace=s.target.value,this._ruleChanged()}}
        />
        <span id="rule-replace-hint" class="muted">${e("rule_replace_hint")}</span>
      </div>
      <label class="check">
        <input
          type="checkbox"
          .checked=${this._regex}
          @change=${s=>{this._regex=s.target.checked,this._ruleChanged()}}
        />
        <span>${e("rule_regex")}</span>
      </label>
      <div class="live" aria-live="polite">
        ${this._ruleError?l`<span class="hint bad">${this._ruleError}</span>`:t?l`<div class="field">
                <strong>
                  ${i.length===0?e("rule_none"):t.matches===1?e("rule_count_1"):e("rule_count_n",{n:t.matches})}
                </strong>
                ${i.length?l`<ul class="pairs mono">
                      ${i.slice(0,K).map(([s,r])=>l`<li><span class="muted">${s} →</span> ${r}</li>`)}
                      ${i.length>K?l`<li class="muted">
                            ${e("more_renames",{n:i.length-K})}
                          </li>`:c}
                    </ul>`:c}
                ${t.truncated?l`<span class="hint bad">${e("rule_truncated",{n:i.length})}</span>`:c}
                ${t.invalid.length?l`<span class="muted">
                      ${e("rule_invalid",{list:t.invalid.slice(0,5).map(s=>s.entity_id).join(", ")})}
                    </span>`:c}
              </div>`:c}
      </div>
      <div class="actions">
        <button type="submit" class="btn primary" ?disabled=${!i.length||!!this._busy}>
          ${this._busy==="search"?e("searching"):e("search")}
        </button>
      </div>
    `}_renderOrphans(){let e=this._t,t=this._orphans;return l`
      <section class="card" aria-label=${e("orphans_title")}>
        <div class="card-title">
          <span>${e("orphans_title")}</span>
          ${t?l`<span class="count">
                ${t.summary.places===1?e("place_1"):e("places_n",{n:t.summary.places})}
              </span>`:c}
        </div>
        <div class="row muted">
          ${this._busy==="orphans"||!t?e("searching"):t.orphans.length?e("orphans_text"):e("orphans_none")}
        </div>
        ${(t?.orphans??[]).map(i=>l`<div class="orphan">
              <div class="top">
                <span class="mono">${i.entity_id}</span>
                <button
                  type="button"
                  class="link"
                  ?disabled=${!!this._busy}
                  @click=${()=>{this._orphan=i.entity_id,this._query="",this.updateComplete.then(()=>this.renderRoot.querySelector("#entity")?.focus())}}
                >
                  ${e("orphans_assign")}
                </button>
              </div>
              ${i.sources.map(s=>l`<span class="muted">
                    ${this._sourceTitle(s)}:
                    ${s.findings.slice(0,3).map(r=>this._findingLabel(s,r)).join(", ")}${s.findings.length>3?` +${s.findings.length-3}`:""}
                  </span>`)}
            </div>`)}
        ${t&&!t.dashboards_readable?l`<div class="row muted">${e("dashboards_unreadable")}</div>`:c}
        ${t?l`<div class="row">
              <button
                type="button"
                class="link"
                ?disabled=${!!this._busy}
                @click=${()=>void this._loadOrphans()}
              >
                ${e("orphans_again")}
              </button>
            </div>`:c}
      </section>
    `}_renderPending(){let e=this._t,t=this._pending.flatMap(r=>Object.entries(r.renames).map(([o,d])=>({oldId:o,newId:d,places:r.places[o]??0})));if(!t.length)return c;let i=t.reduce((r,o)=>r+o.places,0),s=t.length-D;return l`
      <div class="note info" role="status">
        <div class="body">
          <strong>
            ${i===1?e("pending_heading_1"):e("pending_heading_n",{n:i})}
          </strong>
          <span>${e("pending_text")}</span>
          <ul class="mono">
            ${t.slice(0,D).map(r=>l`<li>${r.oldId} → ${r.newId} (${r.places})</li>`)}
            ${s>0?l`<li>${e("more_renames",{n:s})}</li>`:c}
          </ul>
          <div class="actions" style="justify-content:flex-start">
            <button
              type="button"
              class="btn primary"
              ?disabled=${!!this._busy}
              @click=${this._followUp}
            >
              ${this._busy==="follow"?e("searching"):e("pending_show")}
            </button>
          </div>
        </div>
      </div>
    `}_renderPicker(){let e=this._t,{shown:t,total:i}=this._open?this._options():{shown:[],total:0};return l`
      <div
        class="field"
        @focusout=${s=>{s.currentTarget.contains(s.relatedTarget)||(this._open=!1)}}
      >
        <label class="name" for="entity">${e("entity")}</label>
        <input
          id="entity"
          type="text"
          autocomplete="off"
          spellcheck="false"
          role="combobox"
          aria-expanded=${this._open?"true":"false"}
          aria-controls="entity-options"
          placeholder=${e("entity_placeholder")}
          .value=${this._query}
          @focus=${()=>this._open=!0}
          @input=${s=>{this._query=s.target.value,this._open=!0,this._active=0}}
          @keydown=${s=>this._queryKey(s,t)}
        />
        ${this._open?l`<ul class="options" id="entity-options" role="listbox">
              ${t.length?t.map((s,r)=>l`<li role="option" aria-selected=${r===this._active?"true":"false"}>
                        <button
                          type="button"
                          tabindex="-1"
                          class=${r===this._active?"active":""}
                          @click=${()=>this._pick(s)}
                        >
                          <span class="top">
                            <span>${s.name}</span>
                            ${s.area?l`<span class="muted">${s.area}</span>`:c}
                          </span>
                          <span class="mono muted">${s.id}</span>
                        </button>
                      </li>`):l`<li class="empty">${e("entity_none")}</li>`}
              ${i>t.length?l`<li class="more-options">
                    ${e("entity_more",{shown:t.length,total:i})}
                  </li>`:c}
            </ul>`:c}
      </div>
    `}_renderPicked(){let e=this._t,t=this._name(this._entityId),{area:i,device:s}=this._place(this._entityId),r=this._check(),o=this._suggestions(),d=this._newId===this._entityId;return l`
      <div class="field">
        <span class="name" style="font-weight:500">${e("entity")}</span>
        <div class="picked">
          <div>
            <span>${t}</span>
            <span class="mono muted">${this._entityId}</span>
            ${i||s?l`<span class="muted">${[i,s].filter(Boolean).join(" \xB7 ")}</span>`:c}
          </div>
          <button type="button" class="link" @click=${this._unpick}>${e("entity_change")}</button>
        </div>
      </div>
      <div class="field">
        <label class="name" for="new-id">${e("new_id")}</label>
        <div class="idbox ${d?"":r.ok?"ok":"bad"}">
          <span class="prefix">${this._domain}.</span>
          <input
            id="new-id"
            type="text"
            autocomplete="off"
            autocapitalize="none"
            spellcheck="false"
            aria-describedby="new-id-hint"
            .value=${this._objectId}
            @input=${h=>{this._objectId=h.target.value.trim()}}
          />
        </div>
        <span id="new-id-hint" class="hint ${d?"muted":r.ok?"ok":"bad"}">
          ${r.ok?Re:c} ${d?e("id_empty"):r.text}
        </span>
      </div>
      ${o.length?l`<div class="field">
            <span class="muted">${e("suggestions")}</span>
            <div class="chips">
              ${o.map(h=>l`<button
                    type="button"
                    class="chip ${h===this._objectId?"on":""}"
                    @click=${()=>this._objectId=h}
                  >
                    ${h}
                  </button>`)}
            </div>
          </div>`:c}
      <p class="muted" style="margin:0">${e("keeps_name",{name:t})}</p>
      <div class="actions">
        <button type="submit" class="btn primary" ?disabled=${!r.ok||!!this._busy}>
          ${this._busy==="search"?e("searching"):e("search")}
        </button>
      </div>
    `}_when(e){if(!e.created)return"";let t=new Date(e.created);return Number.isNaN(t.getTime())?"":new Intl.DateTimeFormat(this._language,{dateStyle:"medium",timeStyle:"short"}).format(t)}_renderRecent(){let e=this._t,t=this._jobs.slice(0,6);return l`
      <aside class="card side" aria-label=${e("recent")}>
        <div class="card-title"><span>${e("recent")}</span></div>
        ${t.length?t.map(i=>{let s=Object.values(i.renames),r=i.places===1?e("place_1"):e("places_n",{n:i.places});return l`<div class="row" style="display:flex;flex-direction:column;gap:2px">
                <span class="mono">${s[0]??i.job_id}${s.length>1?` +${s.length-1}`:""}</span>
                <span class="muted">
                  ${this._when(i)} · ${r} ·
                  ${i.status==="done"?this._confirmUndo===i.job_id?l`${e("undo_confirm")}
                          <button type="button" class="link" @click=${()=>this._undo(i.job_id)}>
                            ${e("yes")}
                          </button>
                          /
                          <button type="button" class="link" @click=${()=>this._confirmUndo=""}>
                            ${e("no")}
                          </button>`:l`<button
                          type="button"
                          class="link"
                          ?disabled=${!!this._busy}
                          @click=${()=>this._confirmUndo=i.job_id}
                        >
                          ${this._busy==="undo"?e("undoing"):e("undo")}
                        </button>`:e(`status_${i.status}`)}
                </span>
              </div>`}):l`<div class="row muted">${e("recent_none")}</div>`}
      </aside>
    `}_sourceTitle(e){if(e.kind==="file")return e.name;let t=this._t;if(e.kind==="energy")return t("energy_settings");if(e.kind==="helper")return`${t("helper")} \xB7 ${e.title}`;if(e.kind==="person")return`${t("person")} \xB7 ${e.title}`;let i=e.name.slice(10),s=this.hass.panels[i]?.title;return`${t("dashboard")} \xB7 ${s||(i==="lovelace"?t("dashboard_default"):i)}`}_findingLabel(e,t){let i=this._t;if(e.kind==="file"){let o=[i("line",{n:t.line??0})];return t.where==="comment"&&o.push(i("where_comment")),t.where==="key"&&o.push(i("where_key")),o.join(" \xB7 ")}let s=[];for(let o of t.path??[])/^\d+$/.test(o)&&s.length?s[s.length-1]+=` ${Number(o)+1}`:s.push(o);return(s.length>4?"\u2026 \u203A ":"")+s.slice(-4).join(" \u203A ")+(t.in_key?` \xB7 ${i("where_key")}`:"")}_snippet(e){let t=e.snippet,i=e.offset;if(t.slice(i,i+e.old.length)!==e.old&&(i=t.indexOf(e.old)),i<0)return l`<span class="del">${e.old}</span><span class="ins">${e.new}</span>`;let s=t.slice(0,i),r=t.slice(i+e.old.length);return s.length>70&&(s=`\u2026${s.slice(-70)}`),r.length>70&&(r=`${r.slice(0,70)}\u2026`),l`${s}<span class="del">${e.old}</span><span class="ins">${e.new}</span>${r}`}_problem(e){let t=`problem_${e.code}`;return this._t(t,{id:e.entity_id,detail:e.detail})}_renderGroup(e){if(!e.findings.length)return c;let t=this._t,i=this._checked[e.name]??new Set,s=this._expanded.has(e.name),r=s?e.findings:e.findings.slice(0,Te),o=e.findings.length-Te,d=this._sourceTitle(e);return l`
      <section class="card group" aria-label=${d}>
        <div class="card-title">
          <span class=${e.kind==="file"?"mono":""}>${d}</span>
          <span class="count">
            ${i.size} / ${e.findings.length}
          </span>
        </div>
        ${r.map(h=>{let u=`f-${e.name}-${h.index}`,p=i.has(h.index);return l`<label class="finding ${p?"":"off"}" for=${u}>
            <input
              id=${u}
              type="checkbox"
              .checked=${p}
              @change=${m=>this._toggle(e,h,m.target.checked)}
            />
            <span class="body">
              <span class="muted">${this._findingLabel(e,h)}</span>
              <span class="mono">${this._snippet(h)}</span>
            </span>
            <span class="badge ${h.confidence}">${t(h.confidence)}</span>
          </label>`})}
        <div class="more">
          ${o>0?l`<button type="button" class="link" @click=${()=>this._expand(e)}>
                ${s?t("show_less"):t("show_more",{n:o})}
              </button>`:c}
          <span class="muted">
            <button type="button" class="link" @click=${()=>this._toggleAll(e,!0)}>
              ${t("select_all")}
            </button>
            /
            <button type="button" class="link" @click=${()=>this._toggleAll(e,!1)}>
              ${t("select_none")}
            </button>
          </span>
        </div>
      </section>
    `}_renderPreview(){let e=this._t,t=this._preview,i=Object.entries(t.renames),s=t.already_renamed,r=t.summary,o=t.sources.flatMap(u=>u.warnings.map(p=>({source:u,warning:p}))),d=this._selected,h=d===1?e("apply_1"):d===0&&!s?e("apply_0"):e("apply_n",{n:d});return l`
      <div class="head">
        <div class="step">${e("step",{n:2})} · ${e("step_preview")}</div>
        <h1>
          ${r.places?e(s?"preview_heading_follow_up":"preview_heading"):e("preview_nothing")}
        </h1>
        ${i.slice(0,D).map(([u,p])=>l`<div class="rename">
              <span class="tag old">${u}</span>
              <span class="muted" style="display:flex">${et}</span>
              <span class="tag new">${p}</span>
            </div>`)}
        ${i.length>D?l`<span class="muted">
              ${e("more_renames",{n:i.length-D})}
            </span>`:c}
      </div>
      ${this._renderMessages()}
      ${t.problems.length?l`<div class="note error" role="alert">
            ${I}
            <div class="body">
              <strong>${e("problems_heading")}</strong>
              <ul>
                ${t.problems.map(u=>l`<li>${this._problem(u)}</li>`)}
              </ul>
            </div>
          </div>`:c}
      ${r.places?l`<div class="pills">
            <span class="pill"><strong>${r.places}</strong> ${e("pill_places")}</span>
            <span class="pill"
              ><strong>${t.sources.filter(u=>u.findings.length).length}</strong>
              ${e("pill_sources")}</span
            >
            ${r.uncertain?l`<span class="pill"
                  ><strong>${r.uncertain}</strong> ${e("pill_uncertain")}</span
                >`:c}
            ${r.warnings?l`<span class="pill warn"
                  >${r.warnings===1?e("pill_manual_1"):e("pill_manual_n",{n:r.warnings})}</span
                >`:c}
          </div>`:s?c:l`<p class="muted" style="margin:0">${e("nothing_text")}</p>`}
      ${t.sources.map(u=>this._renderGroup(u))}
      ${r.action_calls?l`<div class="note info" role="note">
            <div class="body">
              <span
                >${r.action_calls===1?e("kept_1"):e("kept_n",{n:r.action_calls})}</span
              >
            </div>
          </div>`:c}
      ${o.length?l`<div class="note" role="note">
            ${I}
            <div class="body">
              <strong>${e("manual_heading")}</strong>
              <span>${e("manual_text")}</span>
              <ul>
                ${o.map(({source:u,warning:p})=>l`<li>
                      ${this._sourceTitle(u)}, ${e("line",{n:p.line})}<br />
                      <span class="mono">${p.snippet}</span>
                    </li>`)}
              </ul>
            </div>
          </div>`:c}
      ${t.notices.length?l`<div class="note" role="note">
            ${I}
            <div class="body">
              <strong>${e("notices_heading")}</strong>
              <span>${e("notices_text")}</span>
              <ul>
                ${t.notices.map(u=>this._renderNotice(u))}
              </ul>
            </div>
          </div>`:c}
      ${t.dashboards_readable?c:l`<p class="muted" style="margin:0">${e("dashboards_unreadable")}</p>`}
      ${t.skipped_files.length?l`<p class="muted" style="margin:0">
            ${e("skipped_files",{files:t.skipped_files.join(", ")})}
          </p>`:c}
      <div class="footer">
        <span class="muted">${e(s?"footer_hint_follow_up":"footer_hint")}</span>
        <span class="actions">
          <button
            type="button"
            class="btn"
            ?disabled=${!!this._busy}
            @click=${()=>{this._view="form",this._error=""}}
          >
            ${e("back")}
          </button>
          <button
            type="button"
            class="btn primary"
            ?disabled=${!t.ok||!!this._busy||s&&d===0}
            @click=${this._apply}
          >
            ${this._busy==="apply"?e("applying"):h}
          </button>
        </span>
      </div>
    `}_renderResult(){let e=this._t,t=this._result,i=t.places_changed,s=Object.values(this._preview?.renames??{}),r=t.places_left+t.warnings+(t.notices_left?.length??0),o=[],d=t.settings_changed.length;if(t.files_changed.length||t.dashboards_changed.length||d){o.push({ok:!0,text:e("ok_backup")});let h=t.files_changed.length,u=t.dashboards_changed.length,p=[h?h===1?e("files_1"):e("files_n",{n:h}):"",u?u===1?e("dashboards_1"):e("dashboards_n",{n:u}):"",d?d===1?e("settings_1"):e("settings_n",{n:d}):""].filter(Boolean),m=p.length>2?`${p.slice(0,-1).join(", ")}${e("and")}${p[p.length-1]}`:p.join(e("and"));o.push({ok:!0,text:e("ok_changed",{what:m})})}return t.files_changed.length&&o.push({ok:!0,text:e("ok_config")}),t.entities_renamed.length&&o.push({ok:!0,text:e("ok_renamed")}),t.reload==="ok"&&o.push({ok:!0,text:e("ok_reload")}),t.reload==="failed"&&o.push({ok:!1,text:e("bad_reload",{list:t.reload_failed.join(", ")})}),t.verified===!0?o.push({ok:!0,text:t.places_left?e("ok_verified_left"):e("ok_verified_none")}):t.verified===!1&&o.push({ok:!1,text:e("bad_verified",{n:t.places_left})}),l`
      <div class="head">
        <div class="step">${e("step",{n:3})} · ${e("step_done")}</div>
        <h1>
          ${i===0?e("done_0"):i===1?e("done_1"):e("done_n",{n:i})}
        </h1>
        <span class="mono" style="color:var(--re-good-text)">${s.join(", ")}</span>
      </div>
      ${this._renderMessages()}
      <div class="columns">
        <ul class="card checks">
          ${o.map(h=>l`<li style=${h.ok?"":"color:var(--re-warn-text)"}>
                ${h.ok?Re:I}<span>${h.text}</span>
              </li>`)}
        </ul>
        <div class="stack">
          ${r?l`<div class="note" role="note">
                <div class="body">
                  <strong
                    >${r===1?e("left_heading_1"):e("left_heading_n",{n:r})}</strong
                  >
                  <span>${e("left_text")}</span>
                  ${this._renderLeft()}
                </div>
              </div>`:c}
          <div class="card panel-body">
            <span>${t.already_renamed?e("undo_text_follow_up"):e("undo_text")}</span>
            <div class="actions">
              <button
                type="button"
                class="btn"
                ?disabled=${!!this._busy}
                @click=${()=>this._undo(t.job_id)}
              >
                ${this._busy==="undo"?e("undoing"):e("undo")}
              </button>
              <button type="button" class="btn primary" @click=${this._another}>
                ${e("another")}
              </button>
            </div>
          </div>
          <span class="muted">
            ${e("coffee_text")}
            <a href=${Qe} target="_blank" rel="noopener noreferrer">${e("coffee_link")}</a>
          </span>
        </div>
      </div>
    `}_renderLeft(){let e=this._preview;if(!e)return c;let t=this._t,i=[];for(let s of e.sources){let r=this._checked[s.name]??new Set;for(let o of s.findings)r.has(o.index)||i.push(l`<li>
              ${this._sourceTitle(s)}, ${this._findingLabel(s,o)}
            </li>`);for(let o of s.warnings)i.push(l`<li>
            ${this._sourceTitle(s)}, ${t("line",{n:o.line})}<br />
            <span class="mono">${o.snippet}</span>
          </li>`)}for(let s of this._result?.notices_left??[])i.push(this._renderNotice(s));return i.length?l`<ul>${i.slice(0,12)}</ul>`:c}_renderNotice(e){let t=this._t,i=e.kind==="area"?t("area"):e.kind==="assistant"?t("assistant"):e.integration;return l`<li>
      ${i} · ${e.title}<br />
      <span class="mono">${e.entity_ids.join(", ")}</span>
    </li>`}};_.styles=Ie,g([j({attribute:!1})],_.prototype,"hass",2),g([j({type:Boolean,reflect:!0})],_.prototype,"narrow",2),g([f()],_.prototype,"_view",2),g([f()],_.prototype,"_busy",2),g([f()],_.prototype,"_error",2),g([f()],_.prototype,"_notice",2),g([f()],_.prototype,"_query",2),g([f()],_.prototype,"_open",2),g([f()],_.prototype,"_active",2),g([f()],_.prototype,"_entityId",2),g([f()],_.prototype,"_objectId",2),g([f()],_.prototype,"_preview",2),g([f()],_.prototype,"_checked",2),g([f()],_.prototype,"_expanded",2),g([f()],_.prototype,"_result",2),g([f()],_.prototype,"_jobs",2),g([f()],_.prototype,"_pending",2),g([f()],_.prototype,"_confirmUndo",2),g([f()],_.prototype,"_conflictJob",2),g([f()],_.prototype,"_mode",2),g([f()],_.prototype,"_find",2),g([f()],_.prototype,"_replace",2),g([f()],_.prototype,"_regex",2),g([f()],_.prototype,"_suggestion",2),g([f()],_.prototype,"_ruleError",2),g([f()],_.prototype,"_orphans",2),g([f()],_.prototype,"_orphan",2),_=g([Se("rename-everywhere-panel")],_);export{_ as RenameEverywherePanel};
